"""Append-only, idempotent settlement of completed match predictions."""
from __future__ import annotations

import fcntl
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from ..errors import DataValidationError, PersistenceError
from ..data.football import FootballDataService, FootballResult
from ..data.basketball import BasketballDataService, BasketballResult
from .predictions import PredictionStore


_Result = FootballResult | BasketballResult


def _aware_utc(value: datetime, label: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise DataValidationError(f"{label} saat dilimli tarih olmalıdır.")
    return value.astimezone(timezone.utc)


def _event_key(*, sport: str, home: str, away: str, competition: str, kickoff: datetime) -> tuple[str, str, str, str, str]:
    """Strict cross-endpoint event key; never fuzzy-matches names or kickoff."""
    normalize = lambda value: " ".join(str(value).casefold().split())
    return (
        normalize(sport), normalize(home), normalize(away),
        normalize(competition), _aware_utc(kickoff, "kickoff").isoformat(),
    )


def _market_outcomes(result: _Result) -> dict[str, bool]:
    home, away = result.home_score, result.away_score
    outcomes: dict[str, bool] = {
        "home_win": home > away,
        "away_win": away > home,
    }
    if result.fixture.sport == "football":
        outcomes["draw"] = home == away
        outcomes["double_chance_1x"] = home >= away
        outcomes["double_chance_x2"] = away >= home
        outcomes["double_chance_12"] = home != away
        outcomes["btts_yes"] = home > 0 and away > 0
        outcomes["btts_no"] = not outcomes["btts_yes"]
        total = home + away
        for line in (1.5, 2.5, 3.5):
            key = str(line).replace(".", "_")
            outcomes[f"over_{key}"] = total > line
            outcomes[f"under_{key}"] = total < line
    else:
        margin = home - away
        for line in (-10.5, -5.5, -3.5, 3.5, 5.5, 10.5):
            key = str(line).replace("-", "minus_").replace(".", "_")
            outcomes[f"home_margin_over_{key}"] = margin > line
        total = home + away
        for line in (210.5, 220.5, 230.5, 240.5):
            key = str(line).replace(".", "_")
            outcomes[f"over_{key}"] = total > line
            outcomes[f"under_{key}"] = total < line
    return outcomes


class SettlementStore:
    """Matches finished provider results to immutable pre-match predictions."""

    def __init__(self, predictions_path: str | Path, settlements_path: str | Path):
        self.predictions = PredictionStore(predictions_path)
        self.path = Path(settlements_path)
        self.last_reconciliation_errors: list[str] = []
        self.last_reconciliation_stats: dict[str, Any] = {}

    def _read_unlocked(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        rows: list[dict[str, Any]] = []
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                for number, line in enumerate(handle, 1):
                    if not line.strip():
                        continue
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise PersistenceError(f"Sonuç dosyası bozuk; satır {number}.") from exc
                    if not isinstance(row, dict) or row.get("status") not in {"SETTLED", "VOID"}:
                        raise PersistenceError(f"Sonuç dosyası şeması geçersiz; satır {number}.")
                    if not isinstance(row.get("prediction_id"), str):
                        raise PersistenceError(f"Sonuç kimliği eksik; satır {number}.")
                    rows.append(row)
        except OSError as exc:
            raise PersistenceError("Sonuç kayıtları okunamadı.") from exc
        return rows

    def list_records(self) -> list[dict[str, Any]]:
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
            raise PersistenceError("Sonuç kayıtları güvenli biçimde okunamadı.") from exc

    def _append_once(self, record: dict[str, Any]) -> dict[str, Any]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        try:
            with lock_path.open("a+", encoding="utf-8") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    existing = self._read_unlocked()
                    if any(row["prediction_id"] == record["prediction_id"] for row in existing):
                        raise PersistenceError("Bu tahmin daha önce sonuçlandırılmış; ikinci kayıt engellendi.")
                    payload = json.dumps(record, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
                    fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
                    with os.fdopen(fd, "a", encoding="utf-8") as output:
                        output.write(payload)
                        output.flush()
                        os.fsync(output.fileno())
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        except PersistenceError:
            raise
        except (OSError, TypeError, ValueError) as exc:
            raise PersistenceError("Sonuç kaydı güvenli biçimde yazılamadı.") from exc
        return record

    def settle(self, result: _Result, *, settled_at: datetime | None = None) -> list[dict[str, Any]]:
        if not isinstance(result, (FootballResult, BasketballResult)):
            raise DataValidationError("Doğrulanmış FootballResult veya BasketballResult gerekli.")
        fixture = result.fixture
        expected_sport = "football" if isinstance(result, FootballResult) else "basketball"
        if fixture.sport != expected_sport or result.status != "finished":
            raise DataValidationError("Sonuç türü veya maç durumu geçersiz.")
        verified_at = _aware_utc(result.verified_at, "verified_at")
        kickoff = _aware_utc(fixture.kickoff, "kickoff")
        now = _aware_utc(settled_at or datetime.now(timezone.utc), "settled_at")
        if verified_at < kickoff or now < kickoff:
            raise DataValidationError("Maç başlangıcından önce sonuç kesinleştirilemez.")
        if result.home_score < 0 or result.away_score < 0:
            raise DataValidationError("Maç skoru negatif olamaz.")
        if fixture.sport == "basketball" and result.home_score == result.away_score:
            raise DataValidationError("Tamamlanmış basketbol maçında beraberlik olamaz.")

        all_predictions = self.predictions.list_records()
        exact_predictions = [row for row in all_predictions
                             if row.get("fixture_identity") == fixture.identity]
        match_method = "provider_identity"
        predictions = exact_predictions
        if not predictions:
            result_key = _event_key(
                sport=fixture.sport, home=fixture.home_name, away=fixture.away_name,
                competition=fixture.competition, kickoff=kickoff,
            )
            predictions = []
            for row in all_predictions:
                try:
                    prediction_key = _event_key(
                        sport=row.get("sport", ""), home=row.get("home_name", ""),
                        away=row.get("away_name", ""), competition=row.get("competition", ""),
                        kickoff=datetime.fromisoformat(row["kickoff"]),
                    )
                except (KeyError, TypeError, ValueError, DataValidationError):
                    continue
                if prediction_key == result_key:
                    predictions.append(row)
            match_method = "strict_event_fallback"
        if not predictions:
            return []
        already_settled = {row["prediction_id"] for row in self.list_records()}
        result_rows: list[dict[str, Any]] = []
        actual = _market_outcomes(result)
        for prediction in predictions:
            # Re-running daily reconciliation is safe: an existing settlement
            # or VOID record is left untouched and is not duplicated.
            if prediction["prediction_id"] in already_settled:
                continue
            if prediction.get("sport") != fixture.sport:
                raise DataValidationError("Tahmin ve sonuç spor türleri eşleşmiyor.")
            if prediction.get("sport") != fixture.sport:
                raise DataValidationError("Tahmin ve sonuç spor türleri eşleşmiyor.")
            pred_kickoff = _aware_utc(datetime.fromisoformat(prediction["kickoff"]), "prediction.kickoff")
            prediction_key = _event_key(
                sport=prediction.get("sport", ""), home=prediction.get("home_name", ""),
                away=prediction.get("away_name", ""), competition=prediction.get("competition", ""),
                kickoff=pred_kickoff,
            )
            result_key = _event_key(
                sport=fixture.sport, home=fixture.home_name, away=fixture.away_name,
                competition=fixture.competition, kickoff=kickoff,
            )
            if prediction_key != result_key:
                raise DataValidationError("Tahmin ve sonuç takımları, ligi veya başlama zamanı eşleşmiyor.")
            probs = prediction.get("probabilities")
            if not isinstance(probs, dict):
                raise PersistenceError("Tahmin kaydında olasılık haritası eksik.")
            evaluated = {market: {"probability": float(probability), "outcome": actual[market]}
                         for market, probability in probs.items() if market in actual}
            brier = None
            if evaluated:
                brier = sum((item["probability"] - float(item["outcome"])) ** 2 for item in evaluated.values()) / len(evaluated)
                if not math.isfinite(brier):
                    raise PersistenceError("Brier skoru hesaplanamadı.")
            row = {
                "schema_version": 1,
                "prediction_id": prediction["prediction_id"],
                "fixture_identity": prediction["fixture_identity"],
                "result_fixture_identity": fixture.identity,
                "identity_match_method": match_method,
                "prediction_provider_match_id": prediction.get("provider_match_id"),
                "result_provider_match_id": fixture.provider_match_id,
                "sport": fixture.sport,
                "status": "SETTLED",
                "settled_at": now.isoformat(),
                "verified_at": verified_at.isoformat(),
                "result_source": fixture.provider,
                "result_status": "finished",
                "home_score": result.home_score,
                "away_score": result.away_score,
                "actual_outcomes": actual,
                "evaluated_markets": evaluated,
                "brier_score_mean_markets": brier,
            }
            result_rows.append(self._append_once(row))
        return result_rows

    def void(self, prediction_id: str, reason: str, *, voided_at: datetime | None = None) -> dict[str, Any]:
        if not isinstance(prediction_id, str) or not prediction_id.strip():
            raise DataValidationError("prediction_id boş olamaz.")
        if not isinstance(reason, str) or not reason.strip():
            raise DataValidationError("VOID işlemi için açıklama zorunludur.")
        predictions = self.predictions.list_records()
        if not any(row["prediction_id"] == prediction_id for row in predictions):
            raise DataValidationError("VOID edilecek tahmin kaydı bulunamadı.")
        now = _aware_utc(voided_at or datetime.now(timezone.utc), "voided_at")
        return self._append_once({
            "schema_version": 1, "prediction_id": prediction_id,
            "status": "VOID", "voided_at": now.isoformat(),
            "reason": reason.strip(),
        })

    def reconcile(self, results: Iterable[_Result], *, settled_at: datetime | None = None) -> list[dict[str, Any]]:
        """Settle all matching predictions; repeated runs remain idempotent per prediction."""
        if isinstance(results, (str, bytes)):
            raise DataValidationError("Sonuçlar liste/iterable olmalıdır.")
        created: list[dict[str, Any]] = []
        for result in results:
            created.extend(self.settle(result, settled_at=settled_at))
        return created

    def reconcile_provider(
        self, client: Any, start_date: Any, end_date: Any, *,
        limit_per_day: int = 100, settled_at: datetime | None = None,
    ) -> list[dict[str, Any]]:
        """Reconcile provider results and expose per-sport coverage diagnostics."""
        self.last_reconciliation_errors = []
        all_results: list[_Result] = []
        reference_time = _aware_utc(settled_at or datetime.now(timezone.utc), "settled_at")
        predictions = self.predictions.list_records()
        self.last_reconciliation_stats = {
            "window_start": str(start_date), "window_end": str(end_date),
            "pending_past_kickoff_predictions": 0, "provider_raw_records": 0,
            "accepted_finished_results": 0, "matched_prediction_fixtures": 0,
            "unmatched_finished_results": 0, "past_predictions_without_result": 0,
            "settled_predictions": 0, "by_sport": {},
        }
        for sport, service_type in (("football", FootballDataService), ("basketball", BasketballDataService)):
            sport_predictions = [row for row in predictions if row.get("sport") == sport and
                isinstance(row.get("kickoff"), str) and
                _aware_utc(datetime.fromisoformat(row["kickoff"]), "prediction.kickoff") <= reference_time]
            raw_count = 0
            class CountingClient:
                def get_fixtures_range(inner_self, **kwargs: Any) -> Any:
                    nonlocal raw_count
                    rows = client.get_fixtures_range(**kwargs)
                    if isinstance(rows, list):
                        raw_count += len(rows)
                    return rows
                def resolve_fixture_identities(inner_self, requested_sport: str, rows: Any) -> Any:
                    resolver = getattr(client, "resolve_fixture_identities", None)
                    return resolver(requested_sport, rows) if callable(resolver) else rows
            try:
                results = service_type(CountingClient()).finished(start_date, end_date, limit_per_day=limit_per_day)
                all_results.extend(results)
                result_ids = {item.fixture.identity for item in results}
                candidate_ids = {row.get("fixture_identity") for row in sport_predictions}
                identity_matched_ids = candidate_ids.intersection(result_ids)
                prediction_event_keys = set()
                result_event_keys = set()
                for row in sport_predictions:
                    try:
                        prediction_event_keys.add(_event_key(
                            sport=row.get("sport", ""), home=row.get("home_name", ""),
                            away=row.get("away_name", ""), competition=row.get("competition", ""),
                            kickoff=datetime.fromisoformat(row["kickoff"]),
                        ))
                    except (KeyError, TypeError, ValueError, DataValidationError):
                        continue
                for item in results:
                    result_event_keys.add(_event_key(
                        sport=item.fixture.sport, home=item.fixture.home_name,
                        away=item.fixture.away_name, competition=item.fixture.competition,
                        kickoff=item.fixture.kickoff,
                    ))
                event_matched_keys = prediction_event_keys.intersection(result_event_keys)
                matched_prediction_ids = set(identity_matched_ids)
                for row in sport_predictions:
                    try:
                        key = _event_key(
                            sport=row.get("sport", ""), home=row.get("home_name", ""),
                            away=row.get("away_name", ""), competition=row.get("competition", ""),
                            kickoff=datetime.fromisoformat(row["kickoff"]),
                        )
                    except (KeyError, TypeError, ValueError, DataValidationError):
                        continue
                    if key in event_matched_keys:
                        matched_prediction_ids.add(row.get("fixture_identity"))
                identity_matched_event_keys = {
                    _event_key(sport=item.fixture.sport, home=item.fixture.home_name,
                               away=item.fixture.away_name, competition=item.fixture.competition,
                               kickoff=item.fixture.kickoff)
                    for item in results if item.fixture.identity in candidate_ids
                }
                stats = {
                    "pending_past_kickoff_predictions": len(sport_predictions),
                    "provider_raw_records": raw_count, "accepted_finished_results": len(results),
                    "identity_matched_prediction_fixtures": len(identity_matched_ids),
                    "strict_event_fallback_fixtures": len(event_matched_keys - identity_matched_event_keys),
                    "matched_prediction_fixtures": len(matched_prediction_ids),
                    "unmatched_finished_results": len(result_event_keys - prediction_event_keys),
                    "past_predictions_without_result": max(0, len(candidate_ids) - len(matched_prediction_ids)),
                }
                self.last_reconciliation_stats["by_sport"][sport] = stats
                for key in ("pending_past_kickoff_predictions", "provider_raw_records",
                            "accepted_finished_results", "matched_prediction_fixtures",
                            "unmatched_finished_results", "past_predictions_without_result"):
                    self.last_reconciliation_stats[key] += stats[key]
            except Exception as exc:
                message = f"{sport}: {type(exc).__name__}: {str(exc)[:240]}"
                self.last_reconciliation_errors.append(message)
                self.last_reconciliation_stats["by_sport"][sport] = {
                    "pending_past_kickoff_predictions": len(sport_predictions),
                    "provider_raw_records": raw_count, "feed_status": "ERROR",
                    "accepted_finished_results": None, "matched_prediction_fixtures": None,
                    "unmatched_finished_results": None, "past_predictions_without_result": None,
                }
                print(f"V8 settlement reconciliation warning: {message}")
        settled = self.reconcile(all_results, settled_at=reference_time)
        self.last_reconciliation_stats["settled_predictions"] = len(settled)
        return settled
