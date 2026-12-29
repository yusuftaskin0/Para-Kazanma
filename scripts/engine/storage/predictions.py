"""Strict append-only JSONL persistence for immutable pre-match predictions."""
from __future__ import annotations

import fcntl
import hashlib
import json
import math
import os
import re
from urllib.parse import urlsplit
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from ..errors import DataValidationError, PersistenceError
from ..models.common import ModelPrediction
from ..schemas import DataQuality, Fixture
from ..simulation.common import SimulationBundle


def _utc(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise DataValidationError("Kayıt ve başlama zamanları saat dilimli olmalıdır.")
    return value.astimezone(timezone.utc)


def _probabilities(value: Mapping[str, float]) -> dict[str, float]:
    if not isinstance(value, Mapping) or not value:
        raise DataValidationError("Tahmin olasılıkları boş olamaz.")
    result: dict[str, float] = {}
    for key, raw in value.items():
        if not isinstance(key, str) or not key.strip() or isinstance(raw, bool):
            raise DataValidationError("Olasılık anahtarı/değeri geçersiz.")
        try:
            number = float(raw)
        except (TypeError, ValueError, OverflowError) as exc:
            raise DataValidationError(f"{key} olasılığı sayısal değil.") from exc
        if not math.isfinite(number) or not 0.0 <= number <= 1.0:
            raise DataValidationError(f"{key} olasılığı 0-1 aralığında olmalıdır.")
        result[key] = number

    # If a complete match-winner market is present, enforce its distribution.
    if {"home_win", "draw", "away_win"}.issubset(result):
        total = result["home_win"] + result["draw"] + result["away_win"]
        if not math.isclose(total, 1.0, rel_tol=0.0, abs_tol=1e-6):
            raise DataValidationError("Futbol 1X2 olasılıkları toplamı 1 olmalıdır.")
    elif {"home_win", "away_win"}.issubset(result):
        total = result["home_win"] + result["away_win"]
        if not math.isclose(total, 1.0, rel_tol=0.0, abs_tol=1e-6):
            raise DataValidationError("İkili maç sonucu olasılıkları toplamı 1 olmalıdır.")
    return result


def _provider_event_metadata(fixture: Fixture) -> dict[str, str | None]:
    """Persist the same provider-issued slug variants accepted by fixture analysis."""
    source = fixture.source_payload if isinstance(fixture.source_payload, Mapping) else {}

    def _first_string(mapping: Mapping[str, Any], keys: tuple[str, ...]) -> str | None:
        for key in keys:
            value = mapping.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        return None

    def slug_value(side: str) -> str | None:
        direct = _first_string(
            source,
            (f"{side}_slug", f"{side}Slug", f"{side}_team_slug"),
        )
        if direct:
            return direct.casefold()
        team = None
        for key in (side, f"{side}_team", f"{side}Team"):
            candidate = source.get(key)
            if isinstance(candidate, Mapping):
                team = candidate
                break
        if team is None and isinstance(source.get("teams"), Mapping):
            candidate = source["teams"].get(side)
            if isinstance(candidate, Mapping):
                team = candidate
        if team is None:
            return None
        nested = _first_string(
            team, ("slug", "team_slug", "teamSlug", "url_slug")
        )
        return nested.casefold() if nested else None

    competition_slug = _first_string(
        source, ("competition_slug", "league_slug", "competitionSlug", "leagueSlug")
    )
    if competition_slug is None:
        for key in ("competition", "league", "tournament"):
            competition = source.get(key)
            if isinstance(competition, Mapping):
                competition_slug = _first_string(
                    competition, ("slug", "competition_slug", "league_slug")
                )
                if competition_slug:
                    break
    lookup_slug = None
    raw_url = source.get("url")
    if isinstance(raw_url, str) and raw_url.strip():
        try:
            parsed = urlsplit(raw_url.strip())
            if raw_url.strip().startswith("/"):
                trusted_path = parsed.path
            elif parsed.scheme in {"http", "https"} and parsed.netloc.casefold().rstrip(".") in {
                "sportscore.com", "www.sportscore.com",
            }:
                trusted_path = parsed.path
            else:
                trusted_path = ""
            candidate = trusted_path.rstrip("/").split("/")[-1]
            if re.fullmatch(r"[A-Za-z0-9_-]{6,100}", candidate):
                lookup_slug = candidate.casefold()
        except ValueError:
            lookup_slug = None
    iddaa_metadata = source.get("iddaa_com")
    iddaa_event_id = None
    if isinstance(iddaa_metadata, Mapping):
        raw_iddaa_id = iddaa_metadata.get("event_id")
        if isinstance(raw_iddaa_id, (str, int)) and not isinstance(raw_iddaa_id, bool):
            candidate = str(raw_iddaa_id).strip()
            if candidate and len(candidate) <= 80:
                iddaa_event_id = candidate
    if iddaa_event_id is None and fixture.provider.strip().casefold() == "iddaa.com":
        iddaa_event_id = fixture.provider_match_id.strip()

    metadata = {
        "home_slug": slug_value("home"),
        "away_slug": slug_value("away"),
        "competition_slug": competition_slug.casefold() if competition_slug else None,
        "lookup_slug": lookup_slug,
    }
    if iddaa_event_id is not None:
        metadata["iddaa_event_id"] = iddaa_event_id
    return metadata


def _safe_odds(odds: Mapping[str, float] | None) -> dict[str, float] | None:
    if odds is None:
        return None
    if not isinstance(odds, Mapping):
        raise DataValidationError("Oranlar bir pazar-değer eşlemesi olmalıdır.")
    clean: dict[str, float] = {}
    for market, raw in odds.items():
        if not isinstance(market, str) or not market.strip() or isinstance(raw, bool):
            raise DataValidationError("Oran pazar/değer alanı geçersiz.")
        try:
            number = float(raw)
        except (TypeError, ValueError, OverflowError) as exc:
            raise DataValidationError(f"{market} oranı sayısal değil.") from exc
        if not math.isfinite(number) or number <= 1.0:
            raise DataValidationError(f"{market} decimal oranı 1'den büyük olmalıdır.")
        clean[market] = number
    return clean


def _bet_assessment(
    probabilities: Mapping[str, float],
    odds: Mapping[str, float] | None,
    minimum_pick_probability: float,
    *,
    odds_parity_verified: bool = True,
) -> dict[str, Any]:
    """Apply a distinct confidence gate and positive-EV check; never promise profit."""
    if (
        isinstance(minimum_pick_probability, bool)
        or not isinstance(minimum_pick_probability, (int, float))
        or not math.isfinite(float(minimum_pick_probability))
        or not 0.70 <= float(minimum_pick_probability) <= 1.0
    ):
        raise DataValidationError("minimum_pick_probability 0.70-1.00 arasında olmalıdır.")
    threshold = float(minimum_pick_probability)
    best_model_market, best_model_probability = max(
        probabilities.items(), key=lambda item: item[1]
    )
    probability_gate = (
        "PASS" if best_model_probability >= threshold else "BELOW_THRESHOLD"
    )
    if not odds:
        return {
            "status": "ODDS_REQUIRED",
            "minimum_probability": threshold,
            "probability_gate": probability_gate,
            "best_model_market": best_model_market,
            "best_model_probability": best_model_probability,
            "market": None,
            "probability": None,
            "decimal_odds": None,
            "raw_implied_probability": None,
            "edge": None,
            "expected_value_per_unit": None,
            "note": "iddaa.com oranı bulunmadığı için EV ve value değerlendirmesi yapılmadı.",
        }

    if not odds_parity_verified:
        return {
            "status": "ODDS_SOURCE_PARITY_UNVERIFIED",
            "minimum_probability": threshold,
            "probability_gate": probability_gate,
            "best_model_market": best_model_market,
            "best_model_probability": best_model_probability,
            "market": None,
            "probability": None,
            "decimal_odds": None,
            "raw_implied_probability": None,
            "edge": None,
            "expected_value_per_unit": None,
            "note": (
                "Dino iddaa_tr fiyatlarının iddaa.com uygulama fiyatlarıyla birebir "
                "paritesi doğrulanmadı; fiyatlar kaydedildi ancak EV/value hesabı engellendi."
            ),
        }

    priced = [
        (market, probability, odds[market], probability * odds[market] - 1.0)
        for market, probability in probabilities.items()
        if market in odds
    ]
    if not priced:
        status = "ODDS_REQUIRED"
        probability_gate = (
            "PASS" if best_model_probability >= threshold else "BELOW_THRESHOLD"
        )
        best = None
    else:
        best_priced_probability = max(item[1] for item in priced)
        probability_gate = (
            "PASS" if best_priced_probability >= threshold else "BELOW_THRESHOLD"
        )
        confident = [item for item in priced if item[1] >= threshold]
        if not confident:
            status, best = "BELOW_MINIMUM_CONFIDENCE", max(priced, key=lambda item: item[1])
        else:
            positive_ev = [item for item in confident if item[3] > 0.0]
            if positive_ev:
                status = "VALUE_CANDIDATE_REVIEW"
                best = max(positive_ev, key=lambda item: (item[3], item[1]))
            else:
                status = "NO_POSITIVE_EXPECTED_VALUE"
                best = max(confident, key=lambda item: (item[3], item[1]))

    if best is None:
        market = probability = decimal_odds = expected_value = implied = edge = None
    else:
        market, probability, decimal_odds, expected_value = best
        implied = 1.0 / decimal_odds
        edge = probability - implied
    return {
        "status": status,
        "minimum_probability": threshold,
        "probability_gate": probability_gate,
        "best_model_market": best_model_market,
        "best_model_probability": best_model_probability,
        "market": market,
        "probability": probability,
        "decimal_odds": decimal_odds,
        "raw_implied_probability": implied,
        "edge": edge,
        "expected_value_per_unit": expected_value,
        "note": (
            "Model olasılığı bağımsız kalibrasyon garantisi değildir; "
            "aday manuel kontrol gerektirir."
        ),
    }



class PredictionStore:
    """Stores one immutable pre-match record per fixture/profile/model version.

    Settlements are intentionally outside this class and belong in the separate
    settlements.jsonl stream introduced in the next stage.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)

    @staticmethod
    def _record_id(fixture_identity: str, profile: str, model_version: str) -> str:
        raw = f"{fixture_identity}|{profile}|{model_version}".encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def _read_unlocked(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        records: list[dict[str, Any]] = []
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                for line_number, line in enumerate(handle, start=1):
                    if not line.strip():
                        continue
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise PersistenceError(f"JSONL bozuk; satır {line_number}.") from exc
                    if not isinstance(row, dict) or row.get("status") != "PENDING":
                        raise PersistenceError(f"Satır {line_number} tahmin kaydı şemasına uymuyor.")
                    if not isinstance(row.get("prediction_id"), str) or not isinstance(row.get("fixture_identity"), str):
                        raise PersistenceError(f"Satır {line_number} kimlik alanları eksik.")
                    records.append(row)
        except OSError as exc:
            raise PersistenceError("Tahmin dosyası okunamadı.") from exc
        return records

    def list_records(self) -> list[dict[str, Any]]:
        """Return validated stored records without modifying the file."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        try:
            with lock_path.open("a+", encoding="utf-8") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_SH)
                try:
                    return self._read_unlocked()
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        except OSError as exc:
            raise PersistenceError("Tahmin kayıtları güvenli biçimde okunamadı.") from exc


    @staticmethod
    def event_key_for_fixture(
        fixture: Fixture, profile: str, model_version: str,
        competition_aliases: Mapping[str, str] | None = None,
    ) -> tuple[str, str, str, str, str, str, str]:
        """Exact event key for duplicate prevention; never used as provider identity."""
        normalize = lambda value: " ".join(str(value).casefold().split())
        aliases = {
            normalize(key): normalize(value)
            for key, value in (competition_aliases or {}).items()
        }
        competition = normalize(fixture.competition)
        return (
            fixture.sport,
            normalize(fixture.home_name),
            normalize(fixture.away_name),
            aliases.get(competition, competition),
            _utc(fixture.kickoff).isoformat(),
            profile.strip(),
            model_version.strip(),
        )

    def existing_prediction_keys(
        self,
        competition_aliases: Mapping[str, str] | None = None,
    ) -> tuple[
        set[tuple[str, str, str]],
        set[tuple[str, str, str, str, str, str, str]],
    ]:
        """Snapshot identity and exact-event idempotency keys once per analysis batch."""
        identity_keys = set()
        event_keys = set()
        normalize = lambda value: " ".join(str(value).casefold().split())
        aliases = {
            normalize(key): normalize(value)
            for key, value in (competition_aliases or {}).items()
        }
        for row in self.list_records():
            profile = str(row.get("profile", "default"))
            model_version = str(row.get("model_version", ""))
            identity = row.get("fixture_identity")
            if isinstance(identity, str):
                identity_keys.add((identity, profile, model_version))
            try:
                normalize = lambda value: " ".join(str(value).casefold().split())
                event_keys.add((
                    str(row.get("sport", "")),
                    normalize(row.get("home_name", "")),
                    normalize(row.get("away_name", "")),
                    aliases.get(
                        normalize(row.get("competition", "")),
                        normalize(row.get("competition", "")),
                    ),
                    _utc(datetime.fromisoformat(row["kickoff"])).isoformat(),
                    profile,
                    model_version,
                ))
            except (KeyError, TypeError, ValueError, DataValidationError):
                continue
        return identity_keys, event_keys

    def save(
        self,
        fixture: Fixture,
        quality: DataQuality,
        prediction: ModelPrediction,
        simulation: SimulationBundle,
        *,
        odds: Mapping[str, float] | None = None,
        odds_captured_at: datetime | None = None,
        odds_source_updated_at: datetime | None = None,
        odds_source_timestamp_verified: bool = False,
        odds_source_timestamp_source: str | None = None,
        odds_response_capture_verified: bool = False,
        odds_source: str = "manual_iddaa_com",
        odds_parity_verified: bool = True,
        odds_mbs: int | None = None,
        odds_mbs_verified: bool = False,
        minimum_pick_probability: float = 0.70,
        profile: str = "default",
        recorded_at: datetime | None = None,
        calibration_source_probabilities: Mapping[str, float] | None = None,
    ) -> dict[str, Any]:
        if not isinstance(fixture, Fixture) or not fixture.provider_match_id.strip():
            raise DataValidationError("Gerçek sağlayıcı maç kimliği olan Fixture zorunludur.")
        if not isinstance(quality, DataQuality) or not quality.eligible or quality.score < 75:
            raise DataValidationError("Veri kalitesi 75/100 altında; tahmin kaydedilemez.")
        if not isinstance(prediction, ModelPrediction):
            raise DataValidationError("ModelPrediction nesnesi zorunludur.")
        if prediction.sport != fixture.sport or prediction.fixture_identity != fixture.identity:
            raise DataValidationError("Model tahmini fikstürle aynı spor ve maç kimliğine ait olmalıdır.")
        if prediction.data_quality_score != quality.score:
            raise DataValidationError("Tahminin kalite puanı kayıt kalite nesnesiyle eşleşmiyor.")
        if not isinstance(simulation, SimulationBundle):
            raise DataValidationError("SimulationBundle nesnesi zorunludur.")
        if simulation.sport != fixture.sport or simulation.fixture_identity != fixture.identity:
            raise DataValidationError("Simülasyon fikstürle aynı spor ve maç kimliğine ait olmalıdır.")
        if not isinstance(profile, str) or not profile.strip():
            raise DataValidationError("Tahmin profili boş olamaz.")

        now = _utc(recorded_at or datetime.now(timezone.utc))
        kickoff = _utc(fixture.kickoff)
        if kickoff <= now:
            raise DataValidationError("Başlamış veya başlama anına gelmiş maç için pre-match tahmin kaydedilemez.")

        probabilities = _probabilities(prediction.probabilities)
        calibration_source = _probabilities(
            calibration_source_probabilities
            if calibration_source_probabilities is not None
            else prediction.probabilities
        )
        clean_odds = _safe_odds(odds)
        if not isinstance(odds_parity_verified, bool):
            raise DataValidationError("odds_parity_verified boolean olmalıdır.")
        if not isinstance(odds_source, str) or not odds_source.strip():
            raise DataValidationError("odds_source boş olmayan metin olmalıdır.")
        if not isinstance(odds_mbs_verified, bool):
            raise DataValidationError("odds_mbs_verified boolean olmalıdır.")
        if odds_mbs is not None and (
            isinstance(odds_mbs, bool)
            or not isinstance(odds_mbs, int)
            or odds_mbs not in {1, 2}
        ):
            raise DataValidationError("odds_mbs yalnızca doğrulanmış 1 veya 2 olabilir.")
        if odds_mbs_verified and (odds_mbs not in {1, 2} or clean_odds is None):
            raise DataValidationError("MBS doğrulaması için aynı fikstüre ait oran ve MBS=1/2 gereklidir.")
        if odds_mbs is not None and not odds_mbs_verified:
            raise DataValidationError("MBS değeri doğrulanmadan tahmin kaydına yazılamaz.")
        bet_assessment = _bet_assessment(
            probabilities, clean_odds, minimum_pick_probability,
            odds_parity_verified=odds_parity_verified,
        )
        if not isinstance(odds_source_timestamp_verified, bool):
            raise DataValidationError("odds_source_timestamp_verified boolean olmalıdır.")
        if not isinstance(odds_response_capture_verified, bool):
            raise DataValidationError("odds_response_capture_verified boolean olmalıdır.")
        source_updated_time = (
            _utc(odds_source_updated_at) if odds_source_updated_at is not None else None
        )
        if odds_source_timestamp_verified and (
            clean_odds is None or source_updated_time is None
            or not isinstance(odds_source_timestamp_source, str)
            or not odds_source_timestamp_source.strip()
        ):
            raise DataValidationError(
                "Kaynak güncelleme zamanı doğrulaması için oran, saat ve kanıt kaynağı gereklidir."
            )
        if not odds_source_timestamp_verified and (
            source_updated_time is not None or odds_source_timestamp_source is not None
        ):
            raise DataValidationError(
                "Doğrulanmamış kaynak güncelleme zamanı tahmin kaydına yazılamaz."
            )
        odds_time = _utc(odds_captured_at) if odds_captured_at is not None else None
        if odds_response_capture_verified and (
            clean_odds is None or odds_time is None
            or odds_source.strip().casefold() != "iddaa.com:sportsbookv2"
        ):
            raise DataValidationError(
                "HTTP yanıt yakalama doğrulaması için doğrudan iddaa.com fiyatı ve yakalama zamanı gereklidir."
            )
        prediction_id = self._record_id(fixture.identity, profile.strip(), prediction.model_version)
        record = {
            "schema_version": 1,
            "prediction_id": prediction_id,
            "idempotency_key": prediction_id,
            "fixture_identity": fixture.identity,
            "fixture": fixture.to_dict(),
            "sport": fixture.sport,
            "competition": fixture.competition,
            "home_name": fixture.home_name,
            "away_name": fixture.away_name,
            "provider": fixture.provider,
            "provider_match_id": fixture.provider_match_id,
            "provider_event": _provider_event_metadata(fixture),
            "recorded_at": now.isoformat(),
            "kickoff": kickoff.isoformat(),
            "status": "PENDING",
            "profile": profile.strip(),
            "engine_version": "8.0.0",
            "model_version": prediction.model_version,
            "data_quality": {"score": quality.score, "eligible": quality.eligible, "notes": list(quality.notes), "breakdown": dict(quality.breakdown)},
            "expected_home": float(prediction.expected_home),
            "expected_away": float(prediction.expected_away),
            "probabilities": probabilities,
            "calibration_source_probabilities": calibration_source,
            "model_warnings": list(prediction.warnings),
            "odds": clean_odds,
            "odds_source": odds_source.strip() if clean_odds is not None else None,
            "odds_parity_verified": (
                odds_parity_verified if clean_odds is not None else None
            ),
            "odds_captured_at": odds_time.isoformat() if odds_time else None,
            "odds_source_updated_at": (
                source_updated_time.isoformat()
                if source_updated_time is not None and odds_source_timestamp_verified else None
            ),
            "odds_source_timestamp_verified": (
                odds_source_timestamp_verified if clean_odds is not None else False
            ),
            "odds_source_timestamp_source": (
                odds_source_timestamp_source.strip()
                if clean_odds is not None and odds_source_timestamp_verified else None
            ),
            "odds_response_capture_verified": (
                odds_response_capture_verified if clean_odds is not None else False
            ),
            # Historical rows written before this field existed remain unknown.
            # Never infer MBS from a fixture's provider ID or another match.
            "odds_mbs": odds_mbs if odds_mbs_verified else None,
            "odds_mbs_verified": odds_mbs_verified,
            "odds_mbs_one_verified": bool(odds_mbs_verified and odds_mbs == 1),
            "bet_assessment": bet_assessment,
            "simulations": {
                "seed": simulation.seed,
                "monte_carlo": {"method": simulation.monte_carlo.method, "runs": simulation.monte_carlo.runs, "seed": simulation.monte_carlo.seed, "probabilities": dict(simulation.monte_carlo.probabilities)},
                "stress_test": {"method": simulation.stress_test.method, "runs": simulation.stress_test.runs, "seed": simulation.stress_test.seed, "probabilities": dict(simulation.stress_test.probabilities)},
                "bootstrap": {"method": simulation.bootstrap.method, "runs": simulation.bootstrap.runs, "seed": simulation.bootstrap.seed, "probabilities": dict(simulation.bootstrap.probabilities), "intervals_95": {k: list(v) for k, v in simulation.bootstrap.intervals_95.items()}},
            },
        }
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            lock_path = self.path.with_suffix(self.path.suffix + ".lock")
            with lock_path.open("a+", encoding="utf-8") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    existing = self._read_unlocked()
                    if any(row["prediction_id"] == prediction_id for row in existing):
                        raise PersistenceError("Bu maç/profil/model sürümü için tahmin zaten kayıtlı; üzerine yazılmadı.")
                    target_event_key = self.event_key_for_fixture(
                        fixture, profile.strip(), prediction.model_version
                    )
                    for row in existing:
                        try:
                            existing_event_key = (
                                str(row["sport"]),
                                " ".join(str(row["home_name"]).casefold().split()),
                                " ".join(str(row["away_name"]).casefold().split()),
                                " ".join(str(row["competition"]).casefold().split()),
                                _utc(datetime.fromisoformat(row["kickoff"])).isoformat(),
                                str(row.get("profile", "default")),
                                str(row.get("model_version", "")),
                            )
                        except (KeyError, TypeError, ValueError, DataValidationError):
                            continue
                        if existing_event_key == target_event_key:
                            raise PersistenceError(
                                "Bu maç olayı aynı profil/model sürümüyle farklı sağlayıcı kimliği kullanılarak zaten kayıtlı."
                            )
                    payload = json.dumps(record, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
                    fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
                    try:
                        with os.fdopen(fd, "a", encoding="utf-8") as output:
                            output.write(payload)
                            output.flush()
                            os.fsync(output.fileno())
                    except Exception:
                        # fdopen owns fd after successful construction.
                        raise
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        except PersistenceError:
            raise
        except (OSError, TypeError, ValueError) as exc:
            raise PersistenceError("Tahmin kaydı diske güvenli biçimde yazılamadı.") from exc
        return record
