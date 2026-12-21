"""End-to-end V8 daily sports analysis orchestration."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import math
from statistics import mean, stdev
from typing import Any, Mapping

from .config import EngineConfig, IDDAA_ODDS_FILE, PREDICTIONS_FILE, ensure_runtime_directories
from .data.basketball import BasketballDataService
from .data.football import FootballDataService
from .data.quality import TeamHistoryQuality, assess_data_quality
from .data.odds import IddaaOddsSnapshot, IddaaOddsStore
from .errors import DataValidationError, PersistenceError
from .integrations.pipeline import DailyIntegrationPipeline
from .models.basketball import BasketballPredictionModel
from .models.football import FootballPredictionModel
from .schemas import Fixture
from .simulation.basketball import BasketballSimulationEngine
from .simulation.football import FootballSimulationEngine
from .storage.predictions import PredictionStore


def _first(mapping: Mapping[str, Any], keys: tuple[str, ...]) -> Any:
    for key in keys:
        value = mapping.get(key)
        if value is not None and value != "":
            return value
    return None


def _team_object(raw: Mapping[str, Any], side: str) -> Any:
    aliases = ("home", "home_team", "homeTeam") if side == "home" else ("away", "away_team", "awayTeam")
    value = _first(raw, aliases)
    if value is None and isinstance(raw.get("teams"), Mapping):
        value = raw["teams"].get(side)
    return value


def _team_name(value: Any) -> str | None:
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, Mapping):
        item = _first(value, ("name", "title", "short_name", "shortName"))
        return str(item).strip() if item is not None else None
    return None


def extract_team_slug(fixture: Fixture, side: str) -> str | None:
    if side not in {"home", "away"}:
        raise ValueError("side home veya away olmalıdır.")
    raw = fixture.source_payload
    value = _team_object(raw, side)
    if isinstance(value, Mapping):
        slug = _first(value, ("slug", "team_slug", "teamSlug", "url_slug"))
        if isinstance(slug, str) and slug.strip():
            return slug.strip()
    slug = _first(raw, (f"{side}_slug", f"{side}Slug", f"{side}_team_slug"))
    return slug.strip() if isinstance(slug, str) and slug.strip() else None


def _aware_time(raw: Mapping[str, Any]) -> datetime | None:
    value = _first(raw, ("kickoff", "start_time", "startTime", "date", "datetime", "timestamp", "time"))
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        stamp = float(value)
        if stamp > 10_000_000_000:
            stamp /= 1000
        try:
            return datetime.fromtimestamp(stamp, tz=timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return parsed.astimezone(timezone.utc) if parsed.tzinfo else None
        except ValueError:
            return None
    return None


def _finished(raw: Mapping[str, Any]) -> bool:
    status = _first(raw, ("status", "match_status", "matchStatus"))
    if isinstance(status, Mapping):
        status = _first(status, ("name", "short", "type"))
    return isinstance(status, str) and status.strip().lower() in {
        "finished", "ft", "full_time", "full-time", "ended", "completed"
    }


def _scores(raw: Mapping[str, Any]) -> tuple[int, int] | None:
    score = raw.get("score")
    if isinstance(score, Mapping):
        home = _first(score, ("home", "home_score", "homeScore"))
        away = _first(score, ("away", "away_score", "awayScore"))
    else:
        home = _first(raw, ("home_score", "homeScore", "score_home"))
        away = _first(raw, ("away_score", "awayScore", "score_away"))
    try:
        if isinstance(home, bool) or isinstance(away, bool) or home is None or away is None:
            return None
        h, a = int(home), int(away)
        if str(home).strip() not in {str(h), f"{h}.0"} or str(away).strip() not in {str(a), f"{a}.0"}:
            return None
        if h < 0 or a < 0:
            return None
        return h, a
    except (TypeError, ValueError, OverflowError):
        return None


def summarize_team_history(
    rows: list[dict[str, Any]],
    team_name: str,
    *,
    as_of: datetime | None = None,
) -> tuple[TeamHistoryQuality, list[float], list[float]]:
    """Use only finished, unambiguous team matches that occurred by the as-of time."""
    cutoff = as_of or datetime.now(timezone.utc)
    if not isinstance(cutoff, datetime):
        raise DataValidationError("Team-history as_of timestamp must be a datetime.")
    if cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise DataValidationError("Team-history as_of timestamp must include a timezone.")
    cutoff = cutoff.astimezone(timezone.utc)
    scored: list[float] = []
    conceded: list[float] = []
    dates: list[datetime] = []
    target = team_name.strip().casefold()
    for row in rows:
        if not isinstance(row, Mapping) or not _finished(row):
            continue
        home_obj, away_obj = _team_object(row, "home"), _team_object(row, "away")
        home_name, away_name = _team_name(home_obj), _team_name(away_obj)
        if not home_name or not away_name:
            continue
        is_home, is_away = home_name.casefold() == target, away_name.casefold() == target
        if is_home == is_away:
            continue
        result = _scores(row)
        kickoff = _aware_time(row)
        if result is None or kickoff is None or kickoff > cutoff:
            continue
        h, a = result
        scored.append(float(h if is_home else a))
        conceded.append(float(a if is_home else h))
        dates.append(kickoff)
    latest = max(dates) if dates else None
    summary = TeamHistoryQuality(
        matches=len(scored),
        latest_match_at=latest,
        scored_mean=mean(scored) if scored else None,
        conceded_mean=mean(conceded) if conceded else None,
        scored_std=stdev(scored) if len(scored) >= 2 else None,
        conceded_std=stdev(conceded) if len(conceded) >= 2 else None,
    )
    return summary, scored, conceded


class V8DailyRunner:
    def __init__(self, config: EngineConfig | None = None, *, client: Any = None,
                 prediction_store: PredictionStore | None = None,
                 integration_pipeline: DailyIntegrationPipeline | None = None):
        self.config = config or EngineConfig.from_env()
        self.client = client
        self.predictions = prediction_store or PredictionStore(PREDICTIONS_FILE)
        self.pipeline = integration_pipeline
        self.analysis_error_details: list[dict[str, str]] = []

    def _analyze_sport(
        self, sport: str, client: Any, now: datetime,
        odds_snapshot: IddaaOddsSnapshot | None = None,
    ) -> tuple[list[dict[str, Any]], int, int, int, int]:
        service = FootballDataService(client) if sport == "football" else BasketballDataService(client)
        fixtures = service.upcoming(now.date(), (now + timedelta(days=7)).date())
        results: list[dict[str, Any]] = []
        blocked = errors = saved = already_recorded = 0
        model = FootballPredictionModel() if sport == "football" else BasketballPredictionModel()
        simulator = FootballSimulationEngine() if sport == "football" else BasketballSimulationEngine()

        history_cache: dict[str, list[dict[str, Any]] | Exception] = {}
        existing_identity_keys, existing_event_keys = self.predictions.existing_prediction_keys()
        prediction_profile = "default"

        def load_history(slug: str) -> list[dict[str, Any]]:
            if slug not in history_cache:
                try:
                    history_cache[slug] = service.team_history(slug, limit=20)
                except Exception as exc:
                    history_cache[slug] = exc
            cached = history_cache[slug]
            if isinstance(cached, Exception):
                raise cached
            return cached

        for fixture in fixtures:
            if fixture.kickoff <= now:
                continue
            try:
                home_slug = extract_team_slug(fixture, "home")
                away_slug = extract_team_slug(fixture, "away")
                if not home_slug or not away_slug:
                    blocked += 1
                    results.append({"fixture": fixture, "decision": "VERİ KALİTESİ YETERSİZ",
                                    "reason": "Sağlayıcı takım geçmişi için gerekli slug alanını vermedi."})
                    continue
                home_rows = load_history(home_slug)
                away_rows = load_history(away_slug)
                home_history, hs, hc = summarize_team_history(
                    home_rows, fixture.home_name, as_of=now
                )
                away_history, aws, awc = summarize_team_history(
                    away_rows, fixture.away_name, as_of=now
                )
                quality = assess_data_quality(
                    fixture, home_history, away_history,
                    source_fetched_at=now, now=now,
                    minimum_score=self.config.min_data_quality,
                )
                if not quality.eligible or quality.score < self.config.min_data_quality:
                    blocked += 1
                    results.append({"fixture": fixture, "decision": "VERİ KALİTESİ YETERSİZ",
                                    "quality": quality.score, "quality_notes": list(quality.notes)})
                    continue
                prediction = model.predict(fixture, home_history, away_history, quality)
                identity_key = (fixture.identity, prediction_profile, prediction.model_version)
                event_key = self.predictions.event_key_for_fixture(
                    fixture, prediction_profile, prediction.model_version
                )
                if identity_key in existing_identity_keys or event_key in existing_event_keys:
                    already_recorded += 1
                    results.append({
                        "fixture": fixture, "decision": "TAHMİN ZATEN KAYITLI",
                        "quality": quality.score,
                        "probabilities": dict(prediction.probabilities),
                        "model_version": prediction.model_version,
                        "simulation_skipped": "Aynı maç/profil/model tahmini daha önce kaydedilmiş.",
                        "bet_assessment": {"status": "EXISTING_IMMUTABLE_RECORD_NOT_REASSESSED"},
                        "warnings": list(prediction.warnings),
                    })
                    continue

                # Do not spend 800,000 simulation draws again on an immutable prediction.
                simulation = simulator.run(
                    prediction, home_scored=hs, home_conceded=hc,
                    away_scored=aws, away_conceded=awc,
                    seed=self.config.random_seed,
                    monte_carlo_runs=self.config.monte_carlo_runs,
                    stress_runs=self.config.stress_runs,
                    bootstrap_runs=self.config.bootstrap_runs,
                )
                matching_odds = odds_snapshot.lookup(fixture) if odds_snapshot else None
                saved_record: dict[str, Any] | None = None
                try:
                    saved_record = self.predictions.save(
                        fixture, quality, prediction, simulation,
                        odds=matching_odds,
                        odds_captured_at=(
                            odds_snapshot.captured_at
                            if odds_snapshot is not None and matching_odds is not None
                            else None
                        ),
                        minimum_pick_probability=self.config.min_pick_probability,
                        profile=prediction_profile, recorded_at=now
                    )
                    saved += 1
                    decision = "TAHMİN KAYDEDİLDİ"
                    existing_identity_keys.add(identity_key)
                    existing_event_keys.add(event_key)
                except PersistenceError as exc:
                    if "zaten kayıtlı" in str(exc):
                        already_recorded += 1
                        decision = "TAHMİN ZATEN KAYITLI"
                        existing_identity_keys.add(identity_key)
                        existing_event_keys.add(event_key)
                    else:
                        raise
                results.append({
                    "fixture": fixture, "decision": decision, "quality": quality.score,
                    "probabilities": dict(prediction.probabilities),
                    "monte_carlo": {"runs": simulation.monte_carlo.runs},
                    "stress_test": {"runs": simulation.stress_test.runs},
                    "bootstrap": {"runs": simulation.bootstrap.runs},
                    "model_version": prediction.model_version,
                    "bet_assessment": (
                        saved_record.get("bet_assessment") if saved_record else None
                    ),
                    "warnings": list(prediction.warnings),
                })
            except Exception as exc:
                errors += 1
                reason = f"{type(exc).__name__}: {str(exc)[:240]}"
                self.analysis_error_details.append({
                    "sport": sport,
                    "fixture": f"{fixture.home_name} - {fixture.away_name}",
                    "reason": reason,
                })
                results.append({"fixture": fixture, "decision": "ANALİZ HATASI",
                                "reason": reason})
        return results, len(fixtures), blocked, saved, already_recorded

    @staticmethod
    def _statistical_report(
        football: list[dict[str, Any]], basketball: list[dict[str, Any]],
        generated_at: str, minimum_data_quality: int = 75,
        minimum_pick_probability: float = 0.70,
        odds_available: bool = False,
    ) -> str:
        odds_note = (
            "iddaa.com odds snapshot yüklendi; yalnızca birebir maç kimliği ve pazar eşleşmesi kullanıldı."
            if odds_available else
            "iddaa.com oran snapshot bulunamadı; EV hesaplanmadı ve bahis adayı üretilmedi."
        )
        lines = [
            "# QUANTITATIVE RISK ENGINE V8.0", "",
            f"- Zaman: {generated_at}",
            f"- Minimum veri kalitesi eşiği: {minimum_data_quality}/100",
            f"- Minimum model olasılığı eşiği: {minimum_pick_probability:.0%}",
            f"- iddaa.com oran durumu: {odds_note}",
            "",
        ]
        for sport, items in (("FUTBOL", football), ("BASKETBOL", basketball)):
            lines.extend([f"## {sport}", ""])
            if not items:
                lines.append("- Fikstür bulunamadı.")
            for item in items:
                fixture = item.get("fixture")
                label = (f"{fixture.home_name} - {fixture.away_name}" if isinstance(fixture, Fixture) else "Bilinmeyen maç")
                lines.append(f"### {label}")
                lines.append(f"- Karar: {item.get('decision')}")
                if "quality" in item:
                    lines.append(f"- Veri kalitesi: {item['quality']}/100")
                if "probabilities" in item:
                    for market, probability in item["probabilities"].items():
                        lines.append(f"- {market}: {probability:.4f}")
                if "reason" in item:
                    lines.append(f"- Açıklama: {item['reason']}")
                if item.get("bet_assessment"):
                    assessment = item["bet_assessment"]
                    lines.append(
                        "- Bahis filtresi: "
                        f"{assessment.get('status')} | "
                        f"Pazar={assessment.get('market')} | "
                        f"Olasılık={assessment.get('probability')} | "
                        f"Oran={assessment.get('decimal_odds')} | "
                        f"EV={assessment.get('expected_value_per_unit')}"
                    )
                if "warnings" in item:
                    lines.extend(f"- Model uyarısı: {warning}" for warning in item["warnings"])
                lines.append("")
        lines.append("> AI yorumları istatistiksel doğrulama değildir; kazanç garantisi verilmez.")
        return "\n".join(lines) + "\n"

    def run(self) -> dict[str, Any]:
        ensure_runtime_directories()
        self.analysis_error_details = []
        now = datetime.now(timezone.utc)
        own_client = self.client is None
        if own_client:
            from scripts.sportscore_client import SportScoreClient
            client = SportScoreClient(timeout=self.config.api_timeout_seconds)
        else:
            client = self.client
        football: list[dict[str, Any]] = []
        basketball: list[dict[str, Any]] = []
        fixture_counts = {"football": 0, "basketball": 0}
        blocked = errors = saved = already_recorded = 0
        source_errors: list[str] = []
        odds_warning: str | None = None
        odds_snapshot: IddaaOddsSnapshot | None = None
        try:
            try:
                odds_snapshot = IddaaOddsStore(IDDAA_ODDS_FILE).load_optional(now=now)
                if odds_snapshot is None:
                    odds_warning = (
                        "iddaa.com oran snapshot bulunamadı; EV hesaplanmadı ve yeni kayıtlar ODDS_REQUIRED olarak işaretlendi."
                    )
                elif not odds_snapshot.fixtures:
                    odds_warning = (
                        "iddaa.com oran snapshot dosyası boş; EV hesaplanmadı ve hiçbir maç için oran avantajı üretilmedi."
                    )
            except DataValidationError as exc:
                odds_warning = f"iddaa.com odds snapshot geçersiz: {str(exc)[:240]}"
                odds_snapshot = None

            for sport in ("football", "basketball"):
                try:
                    items, count, blocked_count, saved_count, duplicate_count = self._analyze_sport(
                        sport, client, now, odds_snapshot=odds_snapshot
                    )
                    fixture_counts[sport] = count
                    blocked += blocked_count
                    saved += saved_count
                    already_recorded += duplicate_count
                    errors += sum(1 for item in items if item.get("decision") == "ANALİZ HATASI")
                    (football if sport == "football" else basketball).extend(items)
                except Exception as exc:
                    source_errors.append(f"{sport}: {type(exc).__name__}: {str(exc)[:300]}")
            if len(source_errors) == 2:
                raise RuntimeError("Her iki spor veri kaynağı da başarısız: " + ", ".join(source_errors))
            generated_at = now.isoformat()
            statistical_report = self._statistical_report(
                football, basketball, generated_at, self.config.min_data_quality,
                self.config.min_pick_probability,
                odds_available=bool(odds_snapshot and odds_snapshot.fixtures),
            )
            if self.pipeline is None:
                self.pipeline = DailyIntegrationPipeline(
                    gemini_key=self.config.gemini_api_key,
                    telegram_token=self.config.telegram_bot_token,
                    telegram_chat_id=self.config.telegram_chat_id,
                    timeout=self.config.api_timeout_seconds,
                )
            integration = self.pipeline.run(
                statistical_report=statistical_report, sportscore_client=client,
                start_date=(now.date() - timedelta(days=7)).isoformat(),
                end_date=now.date().isoformat(), generated_at=generated_at,
                football_fixtures=fixture_counts["football"],
                basketball_fixtures=fixture_counts["basketball"],
                eligible=sum(1 for item in football + basketball if item.get("probabilities")),
                blocked_quality=blocked, analysis_errors=errors,
                saved_predictions=saved, already_recorded_predictions=already_recorded,
                simulation_runs={
                    "monte_carlo": sum(item.get("monte_carlo", {}).get("runs", 0) for item in football + basketball),
                    "stress_test": sum(item.get("stress_test", {}).get("runs", 0) for item in football + basketball),
                    "bootstrap": sum(item.get("bootstrap", {}).get("runs", 0) for item in football + basketball),
                }, source_errors=source_errors + ([odds_warning] if odds_warning else []),
                minimum_data_quality=self.config.min_data_quality,
                minimum_pick_probability=self.config.min_pick_probability,
                odds_snapshot_captured_at=(
                    odds_snapshot.captured_at.isoformat() if odds_snapshot else None
                ),
                analysis_error_details=self.analysis_error_details,
            )
            return {"status": "SUCCEEDED", "fixtures": fixture_counts,
                    "blocked_quality": blocked, "analysis_errors": errors,
                    "saved_predictions": saved, "already_recorded_predictions": already_recorded,
                    "simulation_runs": {
                        "monte_carlo": sum(item.get("monte_carlo", {}).get("runs", 0) for item in football + basketball),
                        "stress_test": sum(item.get("stress_test", {}).get("runs", 0) for item in football + basketball),
                        "bootstrap": sum(item.get("bootstrap", {}).get("runs", 0) for item in football + basketball),
                    }, "source_errors": source_errors + ([odds_warning] if odds_warning else []),
                    "odds_snapshot_captured_at": (
                        odds_snapshot.captured_at.isoformat() if odds_snapshot else None
                    ),
                    "analysis_error_details": list(self.analysis_error_details),
                    "integration": integration}
        finally:
            if own_client:
                client.close()
