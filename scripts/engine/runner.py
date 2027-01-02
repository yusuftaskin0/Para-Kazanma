"""End-to-end V8 daily sports analysis orchestration."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from dataclasses import replace
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, stdev
import time
from typing import Any, Callable, Mapping

from .config import DATA_DIR, REPORTS_DIR, EngineConfig, IDDAA_EVENT_LINKS_FILE, IDDAA_ODDS_FILE, MODEL_STATE_FILE, PREDICTIONS_FILE, ensure_runtime_directories
from .data.basketball import BasketballDataService
from .data.football import FootballDataService
from .data.quality import TeamHistoryQuality, assess_data_quality
from .data.odds import IddaaOddsSnapshot, IddaaOddsStore
from .data.iddaa_com import IddaaComClient, IddaaComOddsProvider
from .errors import DataValidationError, PersistenceError
from .integrations.pipeline import DailyIntegrationPipeline
from .integrations.research import GeminiSearchResearcher
from .learning.calibration import calibrate_market_probabilities
from .models.basketball import BasketballPredictionModel
from .models.football import FootballPredictionModel
from .schemas import Fixture
from .simulation.basketball import BasketballSimulationEngine
from .simulation.football import FootballSimulationEngine
from .storage.predictions import PredictionStore, _bet_assessment
from .storage.iddaa_event_links import IddaaEventLinkStore


def _progress(stage: str, **fields: Any) -> None:
    """Emit a structured, timestamped heartbeat to the Actions log."""
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    details = " ".join(
        f"{key}={str(value).replace(chr(10), ' ')[:180]}"
        for key, value in sorted(fields.items())
        if value is not None
    )
    suffix = f" {details}" if details else ""
    print(f"[V8_PROGRESS] {timestamp} {stage}{suffix}", flush=True)


def fixture_simulation_seed(base_seed: int, fixture_identity: str, model_version: str) -> int:
    """Return a stable per-fixture seed to avoid reusing random streams across matches."""
    if isinstance(base_seed, bool) or not isinstance(base_seed, int) or base_seed < 0:
        raise DataValidationError("base_seed negatif olmayan tam sayı olmalıdır.")
    if not isinstance(fixture_identity, str) or not fixture_identity.strip():
        raise DataValidationError("fixture_identity boş olmayan metin olmalıdır.")
    if not isinstance(model_version, str) or not model_version.strip():
        raise DataValidationError("model_version boş olmayan metin olmalıdır.")
    payload = f"{base_seed}|{fixture_identity.strip()}|{model_version.strip()}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")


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
    slug = None
    if isinstance(value, Mapping):
        candidate = _first(value, ("slug", "team_slug", "teamSlug", "url_slug"))
        if isinstance(candidate, str) and candidate.strip():
            slug = candidate.strip()
    if slug is None:
        candidate = _first(raw, (f"{side}_slug", f"{side}Slug", f"{side}_team_slug"))
        if isinstance(candidate, str) and candidate.strip():
            slug = candidate.strip()
    if slug is None:
        return None

    normalized_slug = slug.casefold()
    if fixture.sport == "basketball":
        competition = " ".join(fixture.competition.casefold().split())
        is_nba = competition in {
            "nba", "national basketball association", "abd amerika basketbol ligi"
        }
        if is_nba:
            # SportScore's live NBA fixture summaries expose city-only slugs
            # for these two franchises; the team-history endpoint requires
            # their canonical franchise slugs. This is NBA-only and exact.
            normalized_slug = {
                "houston": "houston-rockets",
                "utah": "utah-jazz",
            }.get(normalized_slug, normalized_slug)
    return normalized_slug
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
    """Use unique, finished and unambiguous team matches up to the as-of time."""
    cutoff = as_of or datetime.now(timezone.utc)
    if not isinstance(cutoff, datetime):
        raise DataValidationError("Team-history as_of timestamp must be a datetime.")
    if cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise DataValidationError("Team-history as_of timestamp must include a timezone.")
    cutoff = cutoff.astimezone(timezone.utc)
    target = " ".join(team_name.strip().casefold().split())

    # The same provider fixture can appear more than once in a team-history
    # payload. Deduplicate by its complete event tuple. If duplicate rows
    # disagree on the score or side, quarantine that event instead of picking
    # whichever record happened to arrive first.
    events: dict[tuple[str, str, str, str], tuple[bool, int, int, datetime]] = {}
    ambiguous: set[tuple[str, str, str, str]] = set()
    for row in rows:
        if not isinstance(row, Mapping) or not _finished(row):
            continue
        home_obj, away_obj = _team_object(row, "home"), _team_object(row, "away")
        home_name, away_name = _team_name(home_obj), _team_name(away_obj)
        if not home_name or not away_name:
            continue
        home_norm = " ".join(home_name.casefold().split())
        away_norm = " ".join(away_name.casefold().split())
        is_home, is_away = home_norm == target, away_norm == target
        if is_home == is_away:
            continue
        result = _scores(row)
        kickoff = _aware_time(row)
        if result is None or kickoff is None or kickoff > cutoff:
            continue
        competition_value = _first(
            row, ("competition", "league", "tournament", "competition_name", "league_name")
        )
        competition_name = _team_name(competition_value) or ""
        competition_norm = " ".join(competition_name.casefold().split())
        key = (
            home_norm,
            away_norm,
            competition_norm,
            kickoff.astimezone(timezone.utc).isoformat(),
        )
        if key in ambiguous:
            continue
        candidate = (is_home, result[0], result[1], kickoff)
        previous = events.get(key)
        if previous is None:
            events[key] = candidate
        elif previous[:3] != candidate[:3]:
            events.pop(key, None)
            ambiguous.add(key)
        # An identical duplicate is deliberately ignored.

    selected = sorted(events.values(), key=lambda item: item[3])
    scored = [float(home_score if is_home else away_score)
              for is_home, home_score, away_score, _ in selected]
    conceded = [float(away_score if is_home else home_score)
                for is_home, home_score, away_score, _ in selected]
    dates = [kickoff for _, _, _, kickoff in selected]
    latest = max(dates) if dates else None

    def weighted_recent(values: list[float], half_life: float = 5.0) -> float | None:
        if not values:
            return None
        # Rows are chronological; newer games receive exponentially more weight.
        weights = [0.5 ** ((len(values) - 1 - index) / half_life)
                   for index in range(len(values))]
        return sum(value * weight for value, weight in zip(values, weights)) / sum(weights)

    home_events = [event for event in selected if event[0]]
    away_events = [event for event in selected if not event[0]]
    home_scored = [float(home_score) for _, home_score, _, _ in home_events]
    home_conceded = [float(away_score) for _, home_score, away_score, _ in home_events]
    away_scored = [float(away_score) for _, _, away_score, _ in away_events]
    away_conceded = [float(home_score) for _, home_score, _, _ in away_events]
    summary = TeamHistoryQuality(
        matches=len(scored),
        latest_match_at=latest,
        scored_mean=mean(scored) if scored else None,
        conceded_mean=mean(conceded) if conceded else None,
        scored_std=stdev(scored) if len(scored) >= 2 else None,
        conceded_std=stdev(conceded) if len(conceded) >= 2 else None,
        weighted_scored_mean=weighted_recent(scored),
        weighted_conceded_mean=weighted_recent(conceded),
        home_scored_mean=mean(home_scored) if home_scored else None,
        home_conceded_mean=mean(home_conceded) if home_conceded else None,
        home_matches=len(home_events),
        away_scored_mean=mean(away_scored) if away_scored else None,
        away_conceded_mean=mean(away_conceded) if away_conceded else None,
        away_matches=len(away_events),
        home_win_rate=(
            sum(1 for _, home_score, away_score, _ in home_events if home_score > away_score)
            / len(home_events) if home_events else None
        ),
        away_win_rate=(
            sum(1 for _, home_score, away_score, _ in away_events if away_score > home_score)
            / len(away_events) if away_events else None
        ),
    )
    return summary, scored, conceded


def _match_result_forecast(
    item: Mapping[str, Any],
    *,
    minimum_data_quality: int = 75,
    minimum_probability: float = 0.70,
) -> dict[str, Any] | None:
    """Return an explicit 1X2/winner forecast without implying it is a bet."""
    fixture = item.get("fixture")
    probabilities = item.get("probabilities")
    if not isinstance(fixture, Fixture) or not isinstance(probabilities, Mapping):
        return None

    quality = item.get("quality")
    if (
        isinstance(quality, bool)
        or not isinstance(quality, (int, float))
        or not math.isfinite(float(quality))
        or float(quality) < minimum_data_quality
    ):
        return None

    markets = (
        ("home_win", "draw", "away_win")
        if fixture.sport == "football"
        else ("home_win", "away_win")
        if fixture.sport == "basketball"
        else ()
    )
    if not markets:
        return None

    values: dict[str, float] = {}
    for market in markets:
        raw = probabilities.get(market)
        if (
            isinstance(raw, bool)
            or not isinstance(raw, (int, float))
            or not math.isfinite(float(raw))
            or not 0.0 <= float(raw) <= 1.0
        ):
            return None
        values[market] = float(raw)
    if not math.isclose(sum(values.values()), 1.0, rel_tol=0.0, abs_tol=0.02):
        return None

    selected_market = max(markets, key=lambda market: values[market])
    selected_probability = values[selected_market]
    if selected_market == "home_win":
        label = f"{fixture.home_name} kazanır"
    elif selected_market == "away_win":
        label = f"{fixture.away_name} kazanır"
    else:
        label = "Beraberlik"

    def simulation_probability(block_name: str, market: str) -> float | None:
        block = item.get(block_name)
        source = block.get("probabilities") if isinstance(block, Mapping) else None
        raw = source.get(market) if isinstance(source, Mapping) else None
        if (
            isinstance(raw, bool)
            or not isinstance(raw, (int, float))
            or not math.isfinite(float(raw))
            or not 0.0 <= float(raw) <= 1.0
        ):
            return None
        return float(raw)

    mc = simulation_probability("monte_carlo", selected_market)
    stress = simulation_probability("stress_test", selected_market)
    bootstrap = simulation_probability("bootstrap", selected_market)
    bootstrap_block = item.get("bootstrap")
    intervals = (
        bootstrap_block.get("intervals_95")
        if isinstance(bootstrap_block, Mapping) else None
    )
    interval = intervals.get(selected_market) if isinstance(intervals, Mapping) else None
    valid_interval = (
        isinstance(interval, (list, tuple))
        and len(interval) == 2
        and all(
            not isinstance(value, bool)
            and isinstance(value, (int, float))
            and math.isfinite(float(value))
            for value in interval
        )
        and 0.0 <= float(interval[0]) <= float(interval[1]) <= 1.0
    )
    interval_low = float(interval[0]) if valid_interval else None
    interval_high = float(interval[1]) if valid_interval else None
    simulation_values = [mc, stress, bootstrap, interval_low]
    simulation_complete = all(value is not None for value in simulation_values)
    simulation_floor = min(simulation_values) if simulation_complete else None
    model_gate_pass = selected_probability >= minimum_probability
    simulation_gate_pass = (
        simulation_complete and simulation_floor is not None
        and simulation_floor >= minimum_probability
    )
    if not model_gate_pass:
        confidence_status = "MODEL_70_ESIGI_ALTINDA"
    elif not simulation_complete:
        confidence_status = "SIMULASYON_KANITI_EKSIK"
    elif not simulation_gate_pass:
        confidence_status = "SIMULASYON_70_ESIGI_ALTINDA"
    else:
        confidence_status = "MODEL_VE_SIMULASYON_70_ESIGINI_GECTI"

    return {
        "market": selected_market,
        "label": label,
        "probability": selected_probability,
        "probabilities": values,
        "model_gate_pass": model_gate_pass,
        "monte_carlo_probability": mc,
        "stress_test_probability": stress,
        "bootstrap_probability": bootstrap,
        "bootstrap_interval_low": interval_low,
        "bootstrap_interval_high": interval_high,
        "simulation_complete": simulation_complete,
        "simulation_gate_pass": bool(simulation_gate_pass),
        "simulation_floor": simulation_floor,
        "confidence_status": confidence_status,
        "recorded_at": item.get("forecast_recorded_at"),
        "source": item.get("forecast_source"),
    }


def simulation_run_counts(
    config: EngineConfig,
    *,
    has_fresh_exact_odds: bool,
) -> tuple[int, int, int, str]:
    """Use full simulation depth only where a fresh exact quote can support EV."""
    if has_fresh_exact_odds:
        return (
            config.monte_carlo_runs,
            config.stress_runs,
            config.bootstrap_runs,
            "FULL_DEPTH_FRESH_ODDS",
        )
    return (
        config.screening_monte_carlo_runs,
        config.screening_stress_runs,
        config.screening_bootstrap_runs,
        "SCREENING_NO_FRESH_ODDS",
    )


class V8DailyRunner:
    def __init__(self, config: EngineConfig | None = None, *, client: Any = None,
                 prediction_store: PredictionStore | None = None,
                 integration_pipeline: DailyIntegrationPipeline | None = None):
        self.config = config or EngineConfig.from_env()
        self.client = client
        self.predictions = prediction_store or PredictionStore(PREDICTIONS_FILE)
        self.pipeline = integration_pipeline
        self.analysis_error_details: list[dict[str, str]] = []
        self.active_calibrators: dict[str, dict[str, Any]] = {}
        self.calibration_state_warning: str | None = None
        try:
            if MODEL_STATE_FILE.exists():
                state = json.loads(MODEL_STATE_FILE.read_text(encoding="utf-8"))
                calibrators = state.get("active_calibrators", {}) if isinstance(state, dict) else {}
                if isinstance(calibrators, dict):
                    self.active_calibrators = {
                        key: value for key, value in calibrators.items()
                        if isinstance(key, str) and isinstance(value, dict)
                    }
                else:
                    self.calibration_state_warning = "Kalibrasyon durumu şeması geçersiz; ham model olasılıkları kullanılıyor."
        except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
            self.calibration_state_warning = (
                f"Kalibrasyon durumu okunamadı ({type(exc).__name__}); ham model olasılıkları kullanılıyor."
            )

    def _analyze_sport(
        self, sport: str, client: Any, now: datetime,
        odds_snapshot: IddaaOddsSnapshot | None = None,
        fixtures: list[Fixture] | None = None,
        clock: Callable[[], datetime] | None = None,
        competition_aliases: Mapping[str, str] | None = None,
    ) -> tuple[list[dict[str, Any]], int, int, int, int]:
        service = FootballDataService(client) if sport == "football" else BasketballDataService(client)
        fixtures = (
            fixtures
            if fixtures is not None
            else service.upcoming(now.date(), (now + timedelta(days=7)).date())
        )

        def current_time() -> datetime:
            value = clock() if clock is not None else now
            if (
                not isinstance(value, datetime)
                or value.tzinfo is None
                or value.utcoffset() is None
            ):
                raise DataValidationError("Maç analiz saati timezone-aware datetime olmalıdır.")
            return value.astimezone(timezone.utc)

        results: list[dict[str, Any]] = []
        blocked = errors = saved = already_recorded = 0
        sport_started = time.monotonic()
        _progress("sport_analysis_started", sport=sport, fixtures=len(fixtures))
        model = FootballPredictionModel() if sport == "football" else BasketballPredictionModel()
        model_version = model.VERSION
        simulator = FootballSimulationEngine() if sport == "football" else BasketballSimulationEngine()

        history_cache: dict[str, list[dict[str, Any]] | Exception] = {}
        existing_identity_keys, existing_event_keys = self.predictions.existing_prediction_keys(
            competition_aliases=competition_aliases
        )
        prediction_profile = "default"
        list_prediction_records = getattr(self.predictions, "list_records", None)
        existing_prediction_records = (
            list_prediction_records() if callable(list_prediction_records) else []
        )
        existing_records_by_identity: dict[tuple[str, str, str], dict[str, Any]] = {}
        existing_records_by_event: dict[
            tuple[str, str, str, str, str, str, str], dict[str, Any]
        ] = {}
        ambiguous_existing_event_keys: set[tuple[str, str, str, str, str, str, str]] = set()
        normalize_event_name = lambda value: " ".join(str(value).casefold().split())
        normalized_competition_aliases = {
            normalize_event_name(key): normalize_event_name(value)
            for key, value in (competition_aliases or {}).items()
        }
        for stored_row in existing_prediction_records:
            if not isinstance(stored_row, dict):
                continue
            stored_profile = str(stored_row.get("profile", "default"))
            stored_model_version = str(stored_row.get("model_version", ""))
            stored_identity = stored_row.get("fixture_identity")
            if isinstance(stored_identity, str):
                existing_records_by_identity[
                    (stored_identity, stored_profile, stored_model_version)
                ] = stored_row
            try:
                stored_competition = normalize_event_name(stored_row.get("competition", ""))
                stored_kickoff = datetime.fromisoformat(str(stored_row["kickoff"]))
                if stored_kickoff.tzinfo is None or stored_kickoff.utcoffset() is None:
                    continue
                stored_event_key = (
                    str(stored_row.get("sport", "")),
                    normalize_event_name(stored_row.get("home_name", "")),
                    normalize_event_name(stored_row.get("away_name", "")),
                    normalized_competition_aliases.get(
                        stored_competition, stored_competition
                    ),
                    stored_kickoff.astimezone(timezone.utc).isoformat(),
                    stored_profile,
                    stored_model_version,
                )
            except (KeyError, TypeError, ValueError, OverflowError):
                continue
            if stored_event_key in ambiguous_existing_event_keys:
                continue
            previous = existing_records_by_event.get(stored_event_key)
            if (
                previous is not None
                and previous.get("prediction_id") != stored_row.get("prediction_id")
            ):
                existing_records_by_event.pop(stored_event_key, None)
                ambiguous_existing_event_keys.add(stored_event_key)
            else:
                existing_records_by_event[stored_event_key] = stored_row

        def stored_forecast_fields(stored_row: Mapping[str, Any] | None) -> dict[str, Any]:
            if not isinstance(stored_row, Mapping):
                return {}
            data_quality = stored_row.get("data_quality")
            quality_score = (
                data_quality.get("score")
                if isinstance(data_quality, Mapping) else None
            )
            simulations = stored_row.get("simulations")
            simulations = simulations if isinstance(simulations, Mapping) else {}
            monte_carlo = simulations.get("monte_carlo")
            stress_test = simulations.get("stress_test")
            bootstrap = simulations.get("bootstrap")
            return {
                "quality": quality_score,
                "probabilities": stored_row.get("probabilities"),
                "monte_carlo": monte_carlo if isinstance(monte_carlo, Mapping) else {},
                "stress_test": stress_test if isinstance(stress_test, Mapping) else {},
                "bootstrap": bootstrap if isinstance(bootstrap, Mapping) else {},
                "forecast_source": "KAYITLI_DEGISMEZ_TAHMIN",
                "forecast_recorded_at": stored_row.get("recorded_at"),
                "warnings": stored_row.get("model_warnings", []),
            }

        def load_history(slug: str) -> list[dict[str, Any]]:
            if slug not in history_cache:
                history_started = time.monotonic()
                _progress("team_history_started", sport=sport, slug=slug)
                try:
                    history_cache[slug] = service.team_history(slug, limit=20)
                    _progress(
                        "team_history_completed", sport=sport, slug=slug,
                        rows=len(history_cache[slug]),
                        duration_seconds=round(time.monotonic() - history_started, 2),
                    )
                except Exception as exc:
                    history_cache[slug] = exc
                    _progress(
                        "team_history_failed", sport=sport, slug=slug,
                        error=f"{type(exc).__name__}: {str(exc)[:140]}",
                        duration_seconds=round(time.monotonic() - history_started, 2),
                    )
            cached = history_cache[slug]
            if isinstance(cached, Exception):
                raise cached
            return cached

        for fixture_index, fixture in enumerate(fixtures, 1):
            fixture_started = time.monotonic()
            _progress(
                "fixture_started", sport=sport, index=fixture_index,
                total=len(fixtures), event=f"{fixture.home_name} - {fixture.away_name}",
            )
            try:
                fixture_now = current_time()
                if fixture.kickoff.astimezone(timezone.utc) <= fixture_now:
                    results.append({
                        "fixture": fixture,
                        "decision": "MAÇ BAŞLADI — PRE-MATCH ANALİZİ ATLANDI",
                        "skip_reason": "KICKOFF_PASSED_BEFORE_ANALYSIS",
                    })
                    continue

                # Existing records stay immutable. Re-run the model only when
                # this exact upcoming fixture has a fresh, exact-identity price;
                # otherwise avoid duplicate work and report the missing price.
                identity_key = (fixture.identity, prediction_profile, model_version)
                event_key = self.predictions.event_key_for_fixture(
                    fixture, prediction_profile, model_version,
                    competition_aliases=competition_aliases,
                )
                is_existing_prediction = (
                    identity_key in existing_identity_keys
                    or event_key in existing_event_keys
                )
                existing_live_odds = (
                    odds_snapshot.lookup(fixture)
                    if is_existing_prediction and odds_snapshot is not None
                    and odds_snapshot.is_fresh(now=fixture_now)
                    else None
                )
                if is_existing_prediction and not existing_live_odds:
                    already_recorded += 1
                    stored_forecast = (
                        existing_records_by_identity.get(identity_key)
                        or existing_records_by_event.get(event_key)
                    )
                    results.append({
                        "fixture": fixture,
                        "decision": "TAHMİN ZATEN KAYITLI — GÜNCEL İDDAA ORANI YOK",
                        "model_version": model_version,
                        "simulation_skipped": (
                            "Güncel iddaa.com oranı bulunmadığından yeni bahis/EV değerlendirmesi "
                            "yapılmadı; kayıtlı maç sonucu tahmini aynen gösteriliyor."
                        ),
                        **stored_forecast_fields(stored_forecast),
                        "bet_assessment": {
                            "status": "ODDS_REQUIRED",
                            "note": "Güncel, birebir iddaa.com oranı bulunamadı.",
                        },
                    })
                    continue

                home_slug = extract_team_slug(fixture, "home")
                away_slug = extract_team_slug(fixture, "away")
                if not home_slug or not away_slug:
                    blocked += 1
                    results.append({"fixture": fixture, "decision": "VERİ KALİTESİ YETERSİZ",
                                    "reason": "Sağlayıcı takım geçmişi için gerekli slug alanını vermedi."})
                    continue
                home_rows = load_history(home_slug)
                away_rows = load_history(away_slug)
                history_now = current_time()
                if fixture.kickoff.astimezone(timezone.utc) <= history_now:
                    results.append({
                        "fixture": fixture,
                        "decision": "MAÇ ANALİZ SIRASINDA BAŞLADI — ATLANDI",
                        "skip_reason": "KICKOFF_PASSED_DURING_HISTORY_FETCH",
                    })
                    continue
                if is_existing_prediction and (
                    odds_snapshot is None
                    or not odds_snapshot.is_fresh(now=history_now)
                    or not odds_snapshot.lookup(fixture)
                ):
                    already_recorded += 1
                    results.append({
                        "fixture": fixture,
                        "decision": "TAHMİN ZATEN KAYITLI — ORAN ANALİZ SIRASINDA ESKİDİ",
                        "bet_assessment": {
                            "status": "STALE_ODDS",
                            "note": "Mevcut tahmin yeniden analiz edilirken iddaa.com fiyatının 15 dakikalık süresi doldu.",
                        },
                    })
                    continue
                home_history, hs, hc = summarize_team_history(
                    home_rows, fixture.home_name, as_of=history_now
                )
                away_history, aws, awc = summarize_team_history(
                    away_rows, fixture.away_name, as_of=history_now
                )
                quality = assess_data_quality(
                    fixture, home_history, away_history,
                    source_fetched_at=now, now=history_now,
                    minimum_score=self.config.min_data_quality,
                )
                if not quality.eligible or quality.score < self.config.min_data_quality:
                    blocked += 1
                    results.append({"fixture": fixture, "decision": "VERİ KALİTESİ YETERSİZ",
                                    "quality": quality.score, "quality_notes": list(quality.notes)})
                    continue
                prediction = model.predict(fixture, home_history, away_history, quality)
                calibration_source_probabilities = dict(prediction.probabilities)
                if self.active_calibrators:
                    try:
                        calibrated_probabilities, applied_markets = calibrate_market_probabilities(
                            prediction.probabilities,
                            model_version=prediction.model_version,
                            active_calibrators=self.active_calibrators,
                        )
                        if applied_markets:
                            prediction = replace(
                                prediction,
                                probabilities=calibrated_probabilities,
                                warnings=prediction.warnings + (
                                    "Holdout doğrulamalı sıcaklık kalibrasyonu uygulandı: "
                                    + ", ".join(applied_markets) + ".",
                                ),
                            )
                    except (TypeError, ValueError, OverflowError) as exc:
                        prediction = replace(
                            prediction,
                            warnings=prediction.warnings + (
                                f"Kalibrasyon uygulanamadı ({type(exc).__name__}); ham model olasılıkları korundu.",
                            ),
                        )

                # Full-depth simulation is reserved for a fresh exact iddaa.com
                # quote. Unpriced fixtures receive a screening distribution only;
                # they cannot pass EV/recommendation gates without fresh odds.
                simulation_odds = (
                    odds_snapshot.lookup(fixture)
                    if odds_snapshot is not None
                    and odds_snapshot.is_fresh(now=history_now)
                    else None
                )
                simulation_mc_runs, simulation_stress_runs, simulation_bootstrap_runs, simulation_profile = (
                    simulation_run_counts(
                        self.config,
                        has_fresh_exact_odds=bool(simulation_odds),
                    )
                )
                simulation_started = time.monotonic()
                _progress(
                    "simulation_started", sport=sport,
                    event=f"{fixture.home_name} - {fixture.away_name}",
                    profile=simulation_profile,
                    monte_carlo=simulation_mc_runs,
                    stress=simulation_stress_runs,
                    bootstrap=simulation_bootstrap_runs,
                )
                simulation = simulator.run(
                    prediction, home_scored=hs, home_conceded=hc,
                    away_scored=aws, away_conceded=awc,
                    seed=fixture_simulation_seed(
                        self.config.random_seed, fixture.identity, prediction.model_version
                    ),
                    monte_carlo_runs=simulation_mc_runs,
                    stress_runs=simulation_stress_runs,
                    bootstrap_runs=simulation_bootstrap_runs,
                )
                _progress(
                    "simulation_completed", sport=sport,
                    event=f"{fixture.home_name} - {fixture.away_name}",
                    duration_seconds=round(time.monotonic() - simulation_started, 2),
                )
                assessment_now = current_time()
                if fixture.kickoff.astimezone(timezone.utc) <= assessment_now:
                    if is_existing_prediction:
                        already_recorded += 1
                    results.append({
                        "fixture": fixture,
                        "decision": "MAÇ SİMÜLASYON SIRASINDA BAŞLADI — ATLANDI",
                        "skip_reason": "KICKOFF_PASSED_DURING_SIMULATION",
                    })
                    continue
                matching_odds = (
                    odds_snapshot.lookup(fixture)
                    if odds_snapshot is not None
                    and odds_snapshot.is_fresh(now=assessment_now)
                    else None
                )
                matching_mbs = (
                    odds_snapshot.mbs_for(fixture)
                    if odds_snapshot is not None and matching_odds is not None
                    else None
                )
                saved_record: dict[str, Any] | None = None
                if is_existing_prediction:
                    # Recalculate with today's team history/model and the current
                    # exact price, but never append a duplicate forecast record.
                    already_recorded += 1
                    saved_record = {
                        "bet_assessment": _bet_assessment(
                            prediction.probabilities,
                            matching_odds,
                            self.config.min_pick_probability,
                            odds_parity_verified=(
                                odds_snapshot.parity_verified
                                if odds_snapshot is not None else False
                            ),
                        )
                    }
                    decision = "MEVCUT TAHMİN GÜNCEL VERİ VE ORANLA YENİDEN ANALİZ EDİLDİ"
                else:
                    try:
                        saved_record = self.predictions.save(
                            fixture, quality, prediction, simulation,
                            odds=matching_odds,
                            odds_captured_at=(
                                odds_snapshot.captured_at
                                if odds_snapshot is not None and matching_odds is not None
                                else None
                            ),
                            odds_source_updated_at=(
                                odds_snapshot.source_updated_at
                                if odds_snapshot is not None and matching_odds is not None
                                else None
                            ),
                            odds_source_timestamp_verified=(
                                odds_snapshot.source_timestamp_verified is True
                                if odds_snapshot is not None and matching_odds is not None
                                else False
                            ),
                            odds_source_timestamp_source=(
                                odds_snapshot.source_timestamp_source
                                if odds_snapshot is not None and matching_odds is not None
                                else None
                            ),
                            odds_response_capture_verified=(
                                odds_snapshot.response_capture_verified is True
                                if odds_snapshot is not None and matching_odds is not None
                                else False
                            ),
                            odds_source=(
                                odds_snapshot.source if odds_snapshot is not None
                                else "no_odds"
                            ),
                            odds_parity_verified=(
                                odds_snapshot.parity_verified
                                if odds_snapshot is not None else False
                            ),
                            odds_mbs=matching_mbs,
                            odds_mbs_verified=matching_mbs in {1, 2},
                            minimum_pick_probability=self.config.min_pick_probability,
                            profile=prediction_profile, recorded_at=assessment_now,
                            calibration_source_probabilities=calibration_source_probabilities,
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
                    "simulation_profile": simulation_profile,
                    "simulation_run_counts": {
                        "monte_carlo": simulation_mc_runs,
                        "stress": simulation_stress_runs,
                        "bootstrap": simulation_bootstrap_runs,
                    },
                    "monte_carlo": {
                        "runs": simulation.monte_carlo.runs,
                        "method": simulation.monte_carlo.method,
                        "probabilities": dict(simulation.monte_carlo.probabilities),
                    },
                    "stress_test": {
                        "runs": simulation.stress_test.runs,
                        "method": simulation.stress_test.method,
                        "probabilities": dict(simulation.stress_test.probabilities),
                    },
                    "bootstrap": {
                        "runs": simulation.bootstrap.runs,
                        "method": simulation.bootstrap.method,
                        "probabilities": dict(simulation.bootstrap.probabilities),
                        "intervals_95": {
                            key: list(value)
                            for key, value in simulation.bootstrap.intervals_95.items()
                        },
                    },
                    "model_version": prediction.model_version,
                    "bet_assessment": (
                        saved_record.get("bet_assessment") if saved_record else None
                    ),
                    "odds_quotes": matching_odds,
                    "odds_captured_at": (
                        odds_snapshot.captured_at.isoformat()
                        if odds_snapshot is not None and matching_odds is not None else None
                    ),
                    "odds_source_updated_at": (
                        odds_snapshot.source_updated_at.isoformat()
                        if odds_snapshot is not None and matching_odds is not None
                        and odds_snapshot.source_updated_at is not None else None
                    ),
                    "odds_source_timestamp_verified": (
                        odds_snapshot.source_timestamp_verified is True
                        if odds_snapshot is not None and matching_odds is not None
                        else False
                    ),
                    "odds_response_capture_verified": (
                        odds_snapshot.response_capture_verified is True
                        if odds_snapshot is not None and matching_odds is not None
                        else False
                    ),
                    "odds_source_timestamp_source": (
                        odds_snapshot.source_timestamp_source
                        if odds_snapshot is not None and matching_odds is not None else None
                    ),
                    "odds_source": odds_snapshot.source if odds_snapshot else None,
                    "odds_parity_verified": (
                        odds_snapshot.parity_verified if odds_snapshot else None
                    ),
                    "odds_mbs_one_verified": (
                        odds_snapshot.mbs_one_verified is True
                        if odds_snapshot is not None and matching_odds is not None
                        else False
                    ),
                    "odds_mbs": (
                        odds_snapshot.mbs_for(fixture)
                        if odds_snapshot is not None and matching_odds is not None else None
                    ),
                    "odds_mbs_verified": (
                        odds_snapshot.mbs_for(fixture) in {1, 2}
                        if odds_snapshot is not None and matching_odds is not None else False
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
            finally:
                _progress(
                    "fixture_completed", sport=sport, index=fixture_index,
                    total=len(fixtures), duration_seconds=round(time.monotonic() - fixture_started, 2),
                )
        _progress(
            "sport_analysis_completed", sport=sport, fixtures=len(fixtures),
            blocked=blocked, saved=saved, already_recorded=already_recorded,
            errors=errors, duration_seconds=round(time.monotonic() - sport_started, 2),
        )
        return results, len(fixtures), blocked, saved, already_recorded

    @staticmethod
    def _statistical_report(
        football: list[dict[str, Any]], basketball: list[dict[str, Any]],
        generated_at: str, minimum_data_quality: int = 75,
        minimum_pick_probability: float = 0.70,
        odds_available: bool = False,
        odds_source: str | None = None,
        odds_parity_verified: bool | None = None,
        odds_provider_stats: Mapping[str, Any] | None = None,
        bet_status_counts: Mapping[str, int] | None = None,
        bet_candidates: list[dict[str, Any]] | None = None,
    ) -> str:
        try:
            report_reference = datetime.fromisoformat(
                str(generated_at).replace("Z", "+00:00")
            )
            if report_reference.tzinfo is None or report_reference.utcoffset() is None:
                report_reference = None
            else:
                report_reference = report_reference.astimezone(timezone.utc)
        except (TypeError, ValueError):
            report_reference = None

        if odds_provider_stats is not None:
            priced = int(odds_provider_stats.get("fixtures_priced", 0) or 0)
            considered = int(odds_provider_stats.get("fixtures_considered", 0) or 0)
            percent = priced / considered if considered else 0.0
            normalized_odds_source = str(odds_source or "").strip().casefold()
            if normalized_odds_source == "iddaa.com:sportsbookv2":
                mbs_one_priced = int(odds_provider_stats.get("fixtures_mbs_one_priced", 0) or 0)
                mbs_one_events = int(odds_provider_stats.get("events_mbs_one", 0) or 0)
                mbs_two_priced = int(odds_provider_stats.get("fixtures_mbs_two_priced", 0) or 0)
                mbs_two_events = int(odds_provider_stats.get("events_mbs_two", 0) or 0)
                mbs_one_percent = mbs_one_priced / mbs_one_events if mbs_one_events else 0.0
                mbs_two_percent = mbs_two_priced / mbs_two_events if mbs_two_events else 0.0
                timestamp_verified = (
                    odds_provider_stats.get("source_timestamp_verified") is True
                    or odds_provider_stats.get("market_timestamp_available") is True
                )
                timestamp_observations = int(
                    odds_provider_stats.get("source_timestamp_observation_count", 0) or 0
                )
                timestamp_missing = int(
                    odds_provider_stats.get("source_timestamp_missing_count", 0) or 0
                )
                source_updated_at = odds_provider_stats.get("source_updated_at")
                response_capture_verified = (
                    odds_provider_stats.get("response_capture_verified") is True
                )
                if timestamp_verified:
                    timestamp_note = (
                        "HTTP Last-Modified ile bookmaker kaynak güncelleme zamanı doğrulandı"
                        f" ({timestamp_observations} gözlem, {timestamp_missing} eksik); "
                        f"en eski kaynak zamanı={source_updated_at or 'raporlanmadı'}. "
                        "15 dakikalık tazelik kapısı bu kaynak zamanına uygulanır."
                    )
                elif response_capture_verified:
                    timestamp_note = (
                        "Bookmaker Last-Modified zamanı sunulmadı; ancak HTTP Date/Age/"
                        "Cache-Control yanıt kanıtı doğrulandı. Fiyatın 15 dakikalık geçerliliği "
                        "yalnızca yanıt yakalama zamanına dayanır; bu, marketin son değişim zamanı değildir."
                    )
                else:
                    timestamp_note = (
                        "Ne HTTP Last-Modified kaynak zamanı ne de güvenilir HTTP yanıt yakalama "
                        "kanıtı doğrulandı; doğrudan fiyatlar EV ve oynanabilir aday üretiminde kullanılamaz."
                    )
                odds_note = (
                    f"Doğrudan iddaa.com akışı: MBS=1 {mbs_one_priced}/{mbs_one_events} "
                    f"({mbs_one_percent:.1%}); MBS=2 {mbs_two_priced}/{mbs_two_events} "
                    f"({mbs_two_percent:.1%}); toplam {priced}/{considered} SportScore fikstürü "
                    f"({percent:.1%}) kesin kimlikle fiyatlandı. {timestamp_note}"
                )
            elif normalized_odds_source == "dino.markets:iddaa_tr":
                odds_note = (
                    f"Dino iddaa_tr yalnızca gölge karşılaştırmasıdır: "
                    f"{priced}/{considered} fikstür ({percent:.1%}) fiyat eşleştirmesi yaptı; "
                    "bu kaynak EV/bahis oranı olarak kullanılmaz."
                )
            else:
                odds_note = (
                    f"Oran sağlayıcı teşhisi: {priced}/{considered} fikstür "
                    f"({percent:.1%}) fiyatlandı; kaynak için özel MBS özeti yok."
                )
        elif odds_available and odds_parity_verified is False:
            odds_note = "iddaa.com fiyat kaynağı doğrulanmadı; EV/value hesabı kapalı."
        elif odds_available:
            odds_note = "iddaa.com oran snapshot yüklendi; yalnızca birebir maç ve pazar eşleşmesi kullanıldı."
        else:
            odds_note = "Kullanılabilir iddaa.com oran snapshot bulunamadı; EV hesaplanmadı."
        simulation_items = [
            item for item in [*football, *basketball]
            if item.get("simulation_profile") in {
                "FULL_DEPTH_FRESH_ODDS", "SCREENING_NO_FRESH_ODDS"
            }
        ]
        full_depth_items = [
            item for item in simulation_items
            if item.get("simulation_profile") == "FULL_DEPTH_FRESH_ODDS"
        ]
        screening_items = [
            item for item in simulation_items
            if item.get("simulation_profile") == "SCREENING_NO_FRESH_ODDS"
        ]

        def _simulation_total(items: list[dict[str, Any]], key: str) -> int:
            total = 0
            for item in items:
                counts = item.get("simulation_run_counts")
                if isinstance(counts, Mapping):
                    value = counts.get(key, 0)
                    if isinstance(value, int) and not isinstance(value, bool) and value > 0:
                        total += value
            return total

        total_mc = _simulation_total(simulation_items, "monte_carlo")
        total_stress = _simulation_total(simulation_items, "stress")
        total_bootstrap = _simulation_total(simulation_items, "bootstrap")

        def _profile_run_values(items: list[dict[str, Any]], key: str) -> str:
            values = sorted({
                str(counts.get(key))
                for item in items
                if isinstance((counts := item.get("simulation_run_counts")), Mapping)
                and isinstance(counts.get(key), int)
                and not isinstance(counts.get(key), bool)
            })
            return ", ".join(values) if values else "YOK"

        lines = [
            "# QUANTITATIVE RISK ENGINE V8.0", "",
            f"- Zaman: {generated_at}",
            f"- Minimum veri kalitesi eşiği: {minimum_data_quality}/100",
            f"- Minimum model olasılığı eşiği: {minimum_pick_probability:.0%}",
            f"- Oran durumu: {odds_note}",
            f"- Oran verisi kaynağı: {odds_source or 'YOK'}",
            f"- iddaa.com doğrudan snapshot/maç-pazar doğrulaması: {'DOĞRULANDI' if odds_parity_verified is True else 'DOĞRULANMADI — EV/value kapalı' if odds_parity_verified is False else 'UYGULANAMAZ'}",
            "- iddaa_tr gölge karşılaştırması ayrı bir tanı raporudur; gölge kaynağın eksik kapsamı doğrudan iddaa.com fiyatlarını yetkisiz kılmaz.",
            "",
            "## Simülasyon yükü",
            f"- Güncel ve kesin oranlı tam derinlikli maç: {len(full_depth_items)}",
            f"- Oransız/eskimiş fiyatlı tarama simülasyonu: {len(screening_items)}",
            f"- Gerçek Monte Carlo tekrar toplamı: {total_mc:,}",
            f"- Gerçek stres testi tekrar toplamı: {total_stress:,}",
            f"- Gerçek bootstrap tekrar toplamı: {total_bootstrap:,}",
            f"- Tam derinlik maç başına tekrarlar: MC={_profile_run_values(full_depth_items, 'monte_carlo')}; stres={_profile_run_values(full_depth_items, 'stress')}; bootstrap={_profile_run_values(full_depth_items, 'bootstrap')}",
            f"- Tarama maç başına tekrarlar: MC={_profile_run_values(screening_items, 'monte_carlo')}; stres={_profile_run_values(screening_items, 'stress')}; bootstrap={_profile_run_values(screening_items, 'bootstrap')}",
            "- Tam derinlik yalnızca taze ve birebir iddaa.com fiyatı olan maçlarda uygulanır; oranı olmayan maçların tarama simülasyonu bahis önerisi üretmek için kullanılamaz.",
            "",
        ]
        if odds_provider_stats is not None:
            stats = odds_provider_stats
            lines.extend([
                "## iddaa.com doğrudan market eşleştirme teşhisi",
                f"- Değerlendirilen gelecek fikstür: {stats.get('fixtures_considered', 0)}",
                f"- Eşlenen lig grubu: {stats.get('mapped_competition_count', 0)}",
                f"- Eşleşmeyen lig: {stats.get('unmapped_competition_count', 0)}",
                f"- Sorgulanan lig: {stats.get('leagues_queried', 0)}",
                f"- Dönen etkinlik: {stats.get('events_returned', 0)}",
                f"- Dönen etkinlik (futbol/basketbol): {stats.get('events_returned_by_sport', {})}",
                f"- MBS ham değer dağılımı (spor bazında): {stats.get('mbs_value_counts_by_sport', {})}",
                f"- MBS=1 dışındaki etkinlikler (MBS=2 ve desteklenmeyen değerler): {stats.get('events_mbs_not_one', 0)}",
                f"- MBS=1 dışı tam kimlik eşleşmesi: {stats.get('events_mbs_not_one_identity_matched', 0)}",
                f"- MBS=1 dışı kesin eşleşme örnekleri: {stats.get('events_mbs_not_one_identity_samples', [])[:8]}",
                f"- MBS=1 uygun etkinlik: {stats.get('events_mbs_one', 0)}",
                f"- MBS=2 uygun etkinlik: {stats.get('events_mbs_two', 0)}",
                f"- MBS=1 etkinlik (futbol/basketbol): {stats.get('events_mbs_one_by_sport', {})}",
                f"- MBS=1 dışı etkinlik (futbol/basketbol): {stats.get('events_mbs_not_one_by_sport', {})}",
                f"- MBS=1 dışı tam kimlik eşleşmesi (futbol/basketbol): {stats.get('events_mbs_not_one_identity_matched_by_sport', {})}",
                f"- Fiyatlanan fikstür (futbol/basketbol): {stats.get('fixtures_priced_by_sport', {})}",
                f"- MBS=1 etkinliklerinde tam kimlik eşleşme oranı: {stats.get('mbs_one_identity_match_rate', 0):.1%}",
                f"- MBS=1 etkinliklerinde fiyatlanan oranı: {stats.get('mbs_one_priced_rate', 0):.1%}",
                f"- Takım/lig/saat ile kimliği eşleşen etkinlik: {stats.get('events_identity_matched', 0)}",
                f"- Kullanılabilir fiyatı eşleşen fikstür: {stats.get('fixtures_priced', 0)}",
                f"- HTTP Last-Modified bookmaker güncelleme zamanı: {'DOĞRULANDI' if (stats.get('source_timestamp_verified') is True or stats.get('market_timestamp_available') is True) else 'SUNULMADI/DOĞRULANMADI'}",
                f"- HTTP yanıt yakalama tazeliği: {'DOĞRULANDI' if stats.get('response_capture_verified') is True else 'DOĞRULANMADI'}",
                f"- Kaynak zamanı kanıtı: {stats.get('source_timestamp_source') or 'YOK'}",
                f"- Kaynak zamanı gözlem sayısı: {stats.get('source_timestamp_observation_count', 0)}",
                f"- Kaynak zamanı eksik yanıt sayısı: {stats.get('source_timestamp_missing_count', 0)}",
                f"- En eski kaynak güncelleme zamanı: {stats.get('source_updated_at_oldest_observed') or stats.get('source_updated_at') or 'BİLİNMİYOR'}",
                f"- En yeni kaynak güncelleme zamanı: {stats.get('source_updated_at_newest_observed') or 'BİLİNMİYOR'}",
                "- 15 dakikalık tazelik: doğrulanmış Last-Modified varsa kaynak güncelleme zamanına; yoksa yalnızca doğrulanmış HTTP yanıt yakalama zamanına uygulanır. Yakalama zamanı bookmaker market değişim zamanı olarak sunulmaz.",
                f"- Kullanılabilir pazar fiyatı: {stats.get('prices_mapped', 0)}",
                f"- Eşleşen iddaa market türleri: {stats.get('market_type_counts', {})}",
                f"- Modelde desteklenmeyen iddaa market türleri: {stats.get('unsupported_market_type_counts', {})}",
                f"- Eşlenen model pazarı (spor/pazar): {stats.get('mapped_market_key_counts', {})}",
                f"- Takım adı uyuşmazlığı: {stats.get('team_name_mismatches', stats.get('event_team_name_mismatch_skipped', 0))}",
                f"- Başlama zamanı uyuşmazlığı: {stats.get('kickoff_mismatches', stats.get('event_kickoff_mismatch_skipped', 0))}",
                f"- Güncellik nedeniyle atlanan market: {stats.get('stale_markets_skipped', 0)}",
                f"- Eşleşen etkinlikte kullanılabilir market bulunamadı: {stats.get('events_without_usable_markets', 0)}",
                f"- Eşleşmeyen lig adları (ilk 8): {stats.get('unmapped_competitions', [])[:8]}",
                f"- MBS=1 eşleşmeyen etkinlik örnekleri: {stats.get('unmatched_mbs_one_samples', [])[:8]}",
                "",
            ])
        forecast_rows: list[tuple[str, str, dict[str, Any]]] = []
        for sport_label, items in (("FUTBOL", football), ("BASKETBOL", basketball)):
            for item in items:
                forecast = _match_result_forecast(
                    item,
                    minimum_data_quality=minimum_data_quality,
                    minimum_probability=minimum_pick_probability,
                )
                fixture = item.get("fixture")
                if forecast is not None and isinstance(fixture, Fixture):
                    forecast_rows.append((sport_label, f"{fixture.home_name} - {fixture.away_name}", forecast))
        lines.extend([
            "## MAÇ SONUCU TAHMİNLERİ (1X2 — bahis önerisi değildir)",
            f"- Veri kalitesi ve 1X2 tahmini bulunan maç: {len(forecast_rows)}",
            f"- Model olasılığı en az {minimum_pick_probability:.0%} olan sonuç: "
            f"{sum(1 for _, _, row in forecast_rows if row['model_gate_pass'])}",
            f"- Model + MC + stres + bootstrap %95 alt sınır kapısını geçen sonuç: "
            f"{sum(1 for _, _, row in forecast_rows if row['confidence_status'] == 'MODEL_VE_SIMULASYON_70_ESIGINI_GECTI')}",
        ])
        if forecast_rows:
            for sport_label, match_label, forecast in forecast_rows:
                source_note = (
                    f" | kaynak={forecast['source']}"
                    if isinstance(forecast.get("source"), str) else ""
                )
                if isinstance(forecast.get("recorded_at"), str):
                    source_note += f" | kayıt zamanı={forecast['recorded_at']}"
                lines.append(
                    f"- {sport_label} | {match_label}: **{forecast['label']}** "
                    f"| model={forecast['probability']:.1%} "
                    f"| güven kontrolü={forecast['confidence_status']}{source_note}"
                )
                if forecast["simulation_complete"]:
                    lines.append(
                        f"  - Aynı sonuç için MC={forecast['monte_carlo_probability']:.1%}, "
                        f"stres={forecast['stress_test_probability']:.1%}, "
                        f"bootstrap={forecast['bootstrap_probability']:.1%}, "
                        f"%95 alt sınır={forecast['bootstrap_interval_low']:.1%}"
                    )
        else:
            lines.append("- Bu çalıştırmada yeterli kaliteli veriyle sonuç olasılığı üretilebilen maç yok.")
        lines.extend([
            "- Sonuç yönü, en yüksek model 1X2 olasılığıdır; gerçekleşmiş skor veya kazanç garantisi değildir.",
            "- %70 model ve simülasyon kapıları geçmeyen sonuçlar bilgi amaçlı tahmindir; oynanabilir seçim sayılmaz.",
            "",
        ])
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
                    forecast = _match_result_forecast(
                        item,
                        minimum_data_quality=minimum_data_quality,
                        minimum_probability=minimum_pick_probability,
                    )
                    if forecast is not None:
                        source_text = (
                            f" (kayıt zamanı: {forecast['recorded_at']})"
                            if isinstance(forecast.get("recorded_at"), str) else ""
                        )
                        lines.append(
                            f"- MAÇ SONUCU TAHMİNİ: {forecast['label']} "
                            f"(model {forecast['probability']:.1%}){source_text}"
                        )
                        lines.append(
                            f"- 70% sonuç güven kontrolü: {forecast['confidence_status']}"
                        )
                        if forecast["simulation_complete"]:
                            lines.append(
                                f"- Sonuç simülasyon kontrolü: "
                                f"MC={forecast['monte_carlo_probability']:.1%} | "
                                f"stres={forecast['stress_test_probability']:.1%} | "
                                f"bootstrap={forecast['bootstrap_probability']:.1%} | "
                                f"%95 alt sınır={forecast['bootstrap_interval_low']:.1%}"
                            )
                if "reason" in item:
                    lines.append(f"- Açıklama: {item['reason']}")
                raw_odds_captured_at = item.get("odds_captured_at")
                try:
                    odds_captured_at = datetime.fromisoformat(
                        str(raw_odds_captured_at).replace("Z", "+00:00")
                    )
                except (TypeError, ValueError):
                    odds_captured_at = None
                if (
                    not isinstance(odds_captured_at, datetime)
                    or odds_captured_at.tzinfo is None
                    or odds_captured_at.utcoffset() is None
                ):
                    odds_captured_at = None
                requires_source_timestamp = (
                    item.get("odds_source") == "iddaa.com:sportsbookv2"
                )
                source_timestamp_verified = (
                    item.get("odds_source_timestamp_verified") is True
                    if requires_source_timestamp else True
                )
                response_capture_verified = (
                    item.get("odds_response_capture_verified") is True
                    if requires_source_timestamp else False
                )
                freshness_proof_verified = (
                    source_timestamp_verified or response_capture_verified
                    if requires_source_timestamp else True
                )
                raw_freshness_at = (
                    item.get("odds_source_updated_at")
                    if requires_source_timestamp and source_timestamp_verified
                    else raw_odds_captured_at
                )
                try:
                    odds_freshness_at = datetime.fromisoformat(
                        str(raw_freshness_at).replace("Z", "+00:00")
                    )
                except (TypeError, ValueError):
                    odds_freshness_at = None
                odds_are_fresh = (
                    freshness_proof_verified
                    and report_reference is not None
                    and isinstance(odds_freshness_at, datetime)
                    and odds_freshness_at.tzinfo is not None
                    and odds_freshness_at.utcoffset() is not None
                    and timedelta(0)
                    <= report_reference - odds_freshness_at.astimezone(timezone.utc)
                    <= IddaaOddsSnapshot.MAX_AGE
                )
                has_live_price = bool(item.get("odds_quotes"))
                fixture_is_upcoming = (
                    isinstance(fixture, Fixture)
                    and report_reference is not None
                    and fixture.kickoff.astimezone(timezone.utc) > report_reference
                )
                raw_verified_mbs = item.get("odds_mbs")
                # Legacy records explicitly verified as MBS=1 remain valid; absent MBS never defaults.
                verified_mbs_for_report = (
                    raw_verified_mbs if item.get("odds_mbs_verified") is True and raw_verified_mbs in {1, 2}
                    else 1 if item.get("odds_mbs_one_verified") is True else None
                )
                mbs_verified = verified_mbs_for_report in {1, 2}
                snapshot_block_reason = None
                if has_live_price:
                    if requires_source_timestamp and not freshness_proof_verified:
                        snapshot_block_reason = "ODDS_SOURCE_FRESHNESS_UNVERIFIED"
                    elif not mbs_verified:
                        snapshot_block_reason = "MBS_NOT_VERIFIED"
                    elif not fixture_is_upcoming:
                        snapshot_block_reason = "KICKOFF_PASSED"
                    elif not odds_are_fresh:
                        snapshot_block_reason = "STALE_ODDS"

                assessment = item.get("bet_assessment")
                needs_selected_quote = (
                    isinstance(assessment, Mapping)
                    and (
                        assessment.get("status") == "VALUE_CANDIDATE_REVIEW"
                        or assessment.get("decimal_odds") is not None
                    )
                )
                selected_market = assessment.get("market") if isinstance(assessment, Mapping) else None
                quote_map = item.get("odds_quotes")
                selected_quote = (
                    quote_map.get(selected_market)
                    if isinstance(quote_map, Mapping) and isinstance(selected_market, str)
                    else None
                )
                selected_decimal = assessment.get("decimal_odds") if isinstance(assessment, Mapping) else None
                selected_quote_matches = (
                    isinstance(selected_quote, (int, float))
                    and not isinstance(selected_quote, bool)
                    and math.isfinite(float(selected_quote))
                    and float(selected_quote) > 1.0
                    and isinstance(selected_decimal, (int, float))
                    and not isinstance(selected_decimal, bool)
                    and math.isfinite(float(selected_decimal))
                    and math.isclose(float(selected_quote), float(selected_decimal), rel_tol=0.0, abs_tol=1e-9)
                )
                assessment_block_reason = snapshot_block_reason
                simulation_check_line = None
                if (
                    assessment_block_reason is None
                    and isinstance(assessment, Mapping)
                    and assessment.get("status") == "VALUE_CANDIDATE_REVIEW"
                    and (
                        not needs_selected_quote
                        or (has_live_price and selected_quote_matches)
                    )
                ):
                    selected_market_for_gate = assessment.get("market")
                    mc_values = (
                        item.get("monte_carlo", {}).get("probabilities", {})
                        if isinstance(item.get("monte_carlo"), Mapping) else {}
                    )
                    stress_values = (
                        item.get("stress_test", {}).get("probabilities", {})
                        if isinstance(item.get("stress_test"), Mapping) else {}
                    )
                    bootstrap_block = item.get("bootstrap")
                    bootstrap_values = (
                        bootstrap_block.get("probabilities", {})
                        if isinstance(bootstrap_block, Mapping) else {}
                    )
                    intervals = (
                        bootstrap_block.get("intervals_95", {})
                        if isinstance(bootstrap_block, Mapping) else {}
                    )
                    interval = (
                        intervals.get(selected_market_for_gate)
                        if isinstance(intervals, Mapping)
                        and isinstance(selected_market_for_gate, str)
                        else None
                    )
                    simulation_values = []
                    for values in (mc_values, stress_values, bootstrap_values):
                        value = (
                            values.get(selected_market_for_gate)
                            if isinstance(values, Mapping)
                            and isinstance(selected_market_for_gate, str)
                            else None
                        )
                        if (
                            isinstance(value, bool)
                            or not isinstance(value, (int, float))
                            or not math.isfinite(float(value))
                            or not 0.0 <= float(value) <= 1.0
                        ):
                            simulation_values = []
                            break
                        simulation_values.append(float(value))
                    valid_interval = (
                        isinstance(interval, (list, tuple))
                        and len(interval) == 2
                        and all(
                            not isinstance(value, bool)
                            and isinstance(value, (int, float))
                            and math.isfinite(float(value))
                            for value in interval
                        )
                        and 0.0 <= float(interval[0]) <= float(interval[1]) <= 1.0
                    )
                    if len(simulation_values) != 3 or not valid_interval:
                        assessment_block_reason = "SIMULATION_DATA_REQUIRED"
                    else:
                        interval_low, interval_high = float(interval[0]), float(interval[1])
                        simulation_check_line = (
                            f"- Simülasyon kontrolü ({selected_market_for_gate}): "
                            f"MC={simulation_values[0]:.1%} | "
                            f"stres={simulation_values[1]:.1%} | "
                            f"bootstrap={simulation_values[2]:.1%} | "
                            f"bootstrap %95 aralığı={interval_low:.1%}–{interval_high:.1%}"
                        )
                        if (
                            any(value < minimum_pick_probability for value in simulation_values)
                            or interval_low < minimum_pick_probability
                        ):
                            assessment_block_reason = "SIMULATION_CONFIDENCE_BELOW_MINIMUM"
                        elif (
                            isinstance(selected_decimal, bool)
                            or not isinstance(selected_decimal, (int, float))
                            or not math.isfinite(float(selected_decimal))
                            or float(selected_decimal) <= 1.0
                        ):
                            assessment_block_reason = "ODDS_REQUIRED"
                        else:
                            monte_carlo_expected_value = (
                                simulation_values[0] * float(selected_decimal) - 1.0
                            )
                            stress_expected_value = (
                                simulation_values[1] * float(selected_decimal) - 1.0
                            )
                            bootstrap_lower_expected_value = (
                                interval_low * float(selected_decimal) - 1.0
                            )
                            simulation_check_line += (
                                f" | mcEV={monte_carlo_expected_value:.4f}"
                                f" | stresEV={stress_expected_value:.4f}"
                                f" | bootstrapAltEV={bootstrap_lower_expected_value:.4f}"
                            )
                            if (
                                monte_carlo_expected_value <= 0.0
                                or stress_expected_value <= 0.0
                                or bootstrap_lower_expected_value <= 0.0
                            ):
                                assessment_block_reason = "ROBUST_SIMULATION_EV_NOT_POSITIVE"
                if assessment_block_reason is None and needs_selected_quote:
                    if not has_live_price or not selected_quote_matches:
                        assessment_block_reason = "ODDS_REQUIRED"

                if has_live_price and snapshot_block_reason is None:
                    lines.append(f"- Kaynak oranları: {item['odds_quotes']}")
                    lines.append(f"- MBS doğrulaması: {verified_mbs_for_report} (DOĞRULANDI)")
                    if requires_source_timestamp:
                        lines.append(
                            f"- Oran kaynak güncelleme zamanı: "
                            f"{odds_freshness_at.astimezone(timezone.utc).isoformat()} "
                            f"({item.get('odds_source_timestamp_source') or 'kanıt kaynağı belirtilmedi'})"
                        )
                    if odds_captured_at is not None:
                        lines.append(
                            f"- Oran yakalama zamanı: "
                            f"{odds_captured_at.astimezone(timezone.utc).isoformat()}"
                        )
                    lines.append(
                        f"- Oran geçerlilik üst sınırı: "
                        f"{(odds_freshness_at.astimezone(timezone.utc) + IddaaOddsSnapshot.MAX_AGE).isoformat()}"
                    )
                elif has_live_price:
                    lines.append(
                        f"- Kaynak oranları: GÖSTERİLMİYOR — {snapshot_block_reason}; "
                        "fiyat, MBS veya maç zamanı güncel aday koşullarını karşılamıyor."
                    )
                if isinstance(assessment, Mapping):
                    if assessment_block_reason is not None:
                        lines.append(
                            f"- Bahis filtresi: {assessment_block_reason} | Güncel aday değil; "
                            "oran ve EV değerlendirmesi geçerli kabul edilmedi."
                        )
                        if simulation_check_line is not None:
                            lines.append(simulation_check_line)
                    else:
                        lines.append(
                            "- Bahis filtresi: "
                            f"{assessment.get('status')} | "
                            f"Pazar={assessment.get('market')} | "
                            f"Olasılık={assessment.get('probability')} | "
                            f"Oran={assessment.get('decimal_odds')} | "
                            f"EV={assessment.get('expected_value_per_unit')}"
                        )
                        selected_market = assessment.get("market")
                        if isinstance(selected_market, str):
                            mc = item.get("monte_carlo", {}).get("probabilities", {})
                            stress = item.get("stress_test", {}).get("probabilities", {})
                            bootstrap = item.get("bootstrap", {}).get("probabilities", {})
                            intervals = item.get("bootstrap", {}).get("intervals_95", {})
                            if all(
                                isinstance(values, Mapping)
                                and isinstance(values.get(selected_market), (int, float))
                                for values in (mc, stress, bootstrap)
                            ):
                                interval = intervals.get(selected_market) if isinstance(intervals, Mapping) else None
                                interval_text = (
                                    f"{float(interval[0]):.1%}–{float(interval[1]):.1%}"
                                    if isinstance(interval, (list, tuple))
                                    and len(interval) == 2
                                    else "YOK"
                                )
                                lines.append(
                                    f"- Simülasyon kontrolü ({selected_market}): "
                                    f"MC={float(mc[selected_market]):.1%} | "
                                    f"stres={float(stress[selected_market]):.1%} | "
                                    f"bootstrap={float(bootstrap[selected_market]):.1%} | "
                                    f"bootstrap %95 aralığı={interval_text}"
                                )
                if "warnings" in item:
                    lines.extend(f"- Model uyarısı: {warning}" for warning in item["warnings"])
                lines.append("")
        lines.append("> AI yorumları istatistiksel doğrulama değildir; kazanç garantisi verilmez.")
        if bet_status_counts is not None:
            lines.extend(["", "## Oynanabilir bahis adayı kontrolü"])
            if bet_status_counts:
                lines.extend(f"- {status}: {count}" for status, count in sorted(bet_status_counts.items()))
            if bet_candidates:
                for candidate in bet_candidates:
                    candidate_label = (
                        "ADAY — TEK MAÇ UYGUN"
                        if candidate.get("mbs") == 1
                        else "ADAY — YALNIZCA EN AZ 2 FARKLI MAÇLIK KUPONDA"
                    )
                    lines.append(
                        f"- {candidate_label} (manuel kontrol): {candidate['home']} - {candidate['away']} | "
                        f"{candidate['market']} | MBS={candidate['mbs']} | P={candidate['probability']:.1%} | "
                        f"oran={candidate['decimal_odds']:.2f} | "
                        f"EV/birim={candidate['expected_value_per_unit']:.4f} | "
                        f"mcEV={candidate.get('monte_carlo_expected_value_per_unit', 0.0):.4f} | "
                        f"stresEV={candidate.get('stress_expected_value_per_unit', 0.0):.4f} | "
                        f"bootstrapAltEV={candidate.get('bootstrap_lower_expected_value_per_unit', 0.0):.4f} | "
                        f"dayanıklılık tabanı={candidate.get('ensemble_floor', 0.0):.1%} | "
                        f"oran yakalama={candidate['odds_captured_at']} | "
                        f"son geçerlilik={candidate['odds_valid_until']}"
                    )
            else:
                lines.append("- Bu çalıştırmada bütün güvenlik kapılarını geçen pozitif-EV adayı yok; sistem bahis önermiyor.")
        return "\n".join(lines) + "\n"

    @staticmethod
    def _build_bet_opportunity_summary(
        results: list[dict[str, Any]],
        minimum_probability: float = 0.70,
        minimum_quality: int = 75,
        *,
        now: datetime | None = None,
    ) -> tuple[dict[str, int], list[dict[str, Any]]]:
        """Expose only exact, positive-EV candidates whose captured odds are still fresh."""
        reference = now or datetime.now(timezone.utc)
        if (
            not isinstance(reference, datetime)
            or reference.tzinfo is None
            or reference.utcoffset() is None
        ):
            raise DataValidationError("Aday değerlendirme zamanı timezone-aware olmalıdır.")
        reference = reference.astimezone(timezone.utc)
        status_counts: dict[str, int] = {}
        candidates: list[dict[str, Any]] = []
        for item in results:
            fixture = item.get("fixture")
            assessment = item.get("bet_assessment")
            if not isinstance(assessment, Mapping):
                continue
            status = str(assessment.get("status", "UNKNOWN"))
            probability = assessment.get("probability")
            decimal_odds = assessment.get("decimal_odds")
            expected_value = assessment.get("expected_value_per_unit")
            quality = item.get("quality")

            # Every assessment that actually used a captured price must be
            # revalidated at report time, not just positive-EV candidates.
            raw_captured_at = item.get("odds_captured_at")
            requires_source_timestamp = (
                item.get("odds_source") == "iddaa.com:sportsbookv2"
            )
            source_timestamp_verified = (
                item.get("odds_source_timestamp_verified") is True
                if requires_source_timestamp else True
            )
            response_capture_verified = (
                item.get("odds_response_capture_verified") is True
                if requires_source_timestamp else False
            )
            freshness_proof_verified = (
                source_timestamp_verified or response_capture_verified
                if requires_source_timestamp else True
            )
            raw_freshness_at = (
                item.get("odds_source_updated_at")
                if requires_source_timestamp and source_timestamp_verified
                else raw_captured_at
            )
            has_price_snapshot = raw_captured_at is not None or bool(item.get("odds_quotes"))
            if not has_price_snapshot and status != "ODDS_REQUIRED":
                status_counts["STALE_ODDS"] = status_counts.get("STALE_ODDS", 0) + 1
                continue
            if has_price_snapshot:
                if requires_source_timestamp and not freshness_proof_verified:
                    status_counts["ODDS_SOURCE_FRESHNESS_UNVERIFIED"] = (
                        status_counts.get("ODDS_SOURCE_FRESHNESS_UNVERIFIED", 0) + 1
                    )
                    continue
                try:
                    freshness_at = datetime.fromisoformat(
                        str(raw_freshness_at).replace("Z", "+00:00")
                    )
                except (TypeError, ValueError):
                    freshness_at = None
                snapshot_fresh = (
                    isinstance(freshness_at, datetime)
                    and freshness_at.tzinfo is not None
                    and freshness_at.utcoffset() is not None
                    and timedelta(0)
                    <= reference - freshness_at.astimezone(timezone.utc)
                    <= IddaaOddsSnapshot.MAX_AGE
                )
                if not snapshot_fresh:
                    status_counts["STALE_ODDS"] = status_counts.get("STALE_ODDS", 0) + 1
                    continue

            if status == "VALUE_CANDIDATE_REVIEW":
                verified_mbs = (
                    item.get("odds_mbs")
                    if item.get("odds_mbs_verified") is True and item.get("odds_mbs") in {1, 2}
                    else 1 if item.get("odds_mbs_one_verified") is True else None
                )
                if verified_mbs not in {1, 2}:
                    status_counts["MBS_NOT_VERIFIED"] = status_counts.get("MBS_NOT_VERIFIED", 0) + 1
                    continue
                selected_market = assessment.get("market")
                quote_map = item.get("odds_quotes")
                quote = (
                    quote_map.get(selected_market)
                    if isinstance(quote_map, Mapping) and isinstance(selected_market, str)
                    else None
                )
                quote_is_exact = (
                    isinstance(quote, (int, float))
                    and not isinstance(quote, bool)
                    and math.isfinite(float(quote))
                    and float(quote) > 1.0
                    and isinstance(decimal_odds, (int, float))
                    and not isinstance(decimal_odds, bool)
                    and math.isfinite(float(decimal_odds))
                    and math.isclose(float(quote), float(decimal_odds), rel_tol=0.0, abs_tol=1e-9)
                )
                if not quote_is_exact:
                    status_counts["ODDS_REQUIRED"] = status_counts.get("ODDS_REQUIRED", 0) + 1
                    continue
                if not isinstance(fixture, Fixture) or fixture.kickoff.astimezone(timezone.utc) <= reference:
                    status_counts["KICKOFF_PASSED"] = status_counts.get("KICKOFF_PASSED", 0) + 1
                    continue

            status_counts[status] = status_counts.get(status, 0) + 1
            if (
                status != "VALUE_CANDIDATE_REVIEW"
                or assessment.get("probability_gate") != "PASS"
                or not isinstance(fixture, Fixture)
                or not isinstance(probability, (int, float))
                or isinstance(probability, bool)
                or not math.isfinite(float(probability))
                or probability < minimum_probability
                or probability > 1.0
                or not isinstance(decimal_odds, (int, float))
                or isinstance(decimal_odds, bool)
                or not math.isfinite(float(decimal_odds))
                or decimal_odds <= 1.0
                or decimal_odds > 10000.0
                or not isinstance(assessment.get("market"), str)
                or not assessment.get("market", "").strip()
                or not isinstance(assessment.get("edge"), (int, float))
                or isinstance(assessment.get("edge"), bool)
                or not math.isfinite(float(assessment.get("edge")))
                or not isinstance(expected_value, (int, float))
                or isinstance(expected_value, bool)
                or not math.isfinite(float(expected_value))
                or expected_value <= 0
                or not isinstance(quality, (int, float))
                or isinstance(quality, bool)
                or not math.isfinite(float(quality))
                or not 0 <= float(quality) <= 100
                or quality < minimum_quality
                or item.get("odds_parity_verified") is not True
                or item.get("odds_source") not in {
                    "iddaa.com:sportsbookv2", "manual_iddaa_com"
                }
            ):
                continue
            captured_at = datetime.fromisoformat(
                str(raw_captured_at).replace("Z", "+00:00")
            ).astimezone(timezone.utc)
            market = assessment.get("market")
            quote_map = item.get("odds_quotes")
            model_probabilities = item.get("probabilities")
            if not isinstance(model_probabilities, Mapping):
                model_probabilities = {
                    market: probability
                } if isinstance(market, str) else {}
            monte_carlo_values = (
                item.get("monte_carlo", {}).get("probabilities", {})
                if isinstance(item.get("monte_carlo"), Mapping) else {}
            )
            stress_values = (
                item.get("stress_test", {}).get("probabilities", {})
                if isinstance(item.get("stress_test"), Mapping) else {}
            )
            bootstrap_block = item.get("bootstrap")
            bootstrap_values = (
                bootstrap_block.get("probabilities", {})
                if isinstance(bootstrap_block, Mapping) else {}
            )
            intervals = (
                bootstrap_block.get("intervals_95", {})
                if isinstance(bootstrap_block, Mapping) else {}
            )

            qualified_for_event: list[dict[str, Any]] = []
            had_positive_ev_market = False
            had_incomplete_simulation = False
            had_robustness_failure = False
            had_robust_simulation_ev_failure = False
            for candidate_market, raw_model_probability in model_probabilities.items():
                if not isinstance(candidate_market, str) or not candidate_market:
                    continue
                if (
                    isinstance(raw_model_probability, bool)
                    or not isinstance(raw_model_probability, (int, float))
                    or not math.isfinite(float(raw_model_probability))
                ):
                    continue
                market_probability = float(raw_model_probability)
                raw_quote = (
                    quote_map.get(candidate_market)
                    if isinstance(quote_map, Mapping) else None
                )
                if (
                    isinstance(raw_quote, bool)
                    or not isinstance(raw_quote, (int, float))
                    or not math.isfinite(float(raw_quote))
                    or float(raw_quote) <= 1.0
                    or float(raw_quote) > 10000.0
                    or market_probability < minimum_probability
                    or market_probability > 1.0
                ):
                    continue
                market_odds = float(raw_quote)
                market_ev = market_probability * market_odds - 1.0
                if market_ev <= 0.0:
                    continue
                had_positive_ev_market = True

                def _market_probability(values: Any) -> float | None:
                    value = values.get(candidate_market) if isinstance(values, Mapping) else None
                    if (
                        isinstance(value, bool)
                        or not isinstance(value, (int, float))
                        or not math.isfinite(float(value))
                        or not 0.0 <= float(value) <= 1.0
                    ):
                        return None
                    return float(value)

                mc_probability = _market_probability(monte_carlo_values)
                stress_market_probability = _market_probability(stress_values)
                bootstrap_market_probability = _market_probability(bootstrap_values)
                interval = intervals.get(candidate_market) if isinstance(intervals, Mapping) else None
                if not (
                    mc_probability is not None
                    and stress_market_probability is not None
                    and bootstrap_market_probability is not None
                    and isinstance(interval, (list, tuple))
                    and len(interval) == 2
                    and all(
                        not isinstance(value, bool)
                        and isinstance(value, (int, float))
                        and math.isfinite(float(value))
                        for value in interval
                    )
                    and 0.0 <= float(interval[0]) <= float(interval[1]) <= 1.0
                ):
                    had_incomplete_simulation = True
                    continue

                interval_low, interval_high = float(interval[0]), float(interval[1])
                if (
                    mc_probability < minimum_probability
                    or stress_market_probability < minimum_probability
                    or bootstrap_market_probability < minimum_probability
                    or interval_low < minimum_probability
                ):
                    had_robustness_failure = True
                    continue

                # A point-estimate EV is not enough: Monte Carlo, stress and
                # the bootstrap 95% lower bound must all remain above break-even.
                monte_carlo_expected_value = mc_probability * market_odds - 1.0
                stress_expected_value = stress_market_probability * market_odds - 1.0
                bootstrap_lower_expected_value = interval_low * market_odds - 1.0
                if (
                    monte_carlo_expected_value <= 0.0
                    or stress_expected_value <= 0.0
                    or bootstrap_lower_expected_value <= 0.0
                ):
                    had_robust_simulation_ev_failure = True
                    continue

                # This is a conservative cross-method floor, not a calibrated
                # probability. It ranks candidates by their weakest independent
                # model/simulation check while EV remains tied to model p.
                ensemble_floor = min(
                    market_probability, mc_probability,
                    stress_market_probability, bootstrap_market_probability,
                    interval_low,
                )
                qualified_for_event.append({
                    "fixture_identity": fixture.identity,
                    "model_version": item.get("model_version"),
                    "odds_parity_verified": True,
                    "selected_quote_verified": True,
                    "sport": fixture.sport,
                    "home": fixture.home_name,
                    "away": fixture.away_name,
                    "competition": fixture.competition,
                    "kickoff": fixture.kickoff.isoformat(),
                    "market": candidate_market,
                    "mbs": verified_mbs,
                    "coupon_minimum_matches": verified_mbs,
                    "single_match_eligible": verified_mbs == 1,
                    "probability": market_probability,
                    "decimal_odds": market_odds,
                    "edge": market_probability - (1.0 / market_odds),
                    "expected_value_per_unit": market_ev,
                    "monte_carlo_probability": mc_probability,
                    "monte_carlo_expected_value_per_unit": monte_carlo_expected_value,
                    "stress_test_probability": stress_market_probability,
                    "stress_expected_value_per_unit": stress_expected_value,
                    "bootstrap_probability": bootstrap_market_probability,
                    "bootstrap_interval_95": [interval_low, interval_high],
                    "bootstrap_lower_expected_value_per_unit": bootstrap_lower_expected_value,
                    "ensemble_floor": ensemble_floor,
                    "data_quality": int(quality),
                    "odds_source": item["odds_source"],
                    "odds_captured_at": raw_captured_at,
                    "odds_source_updated_at": item.get("odds_source_updated_at"),
                    "odds_source_timestamp_verified": (
                        item.get("odds_source_timestamp_verified") is True
                    ),
                    "odds_response_capture_verified": (
                        item.get("odds_response_capture_verified") is True
                    ),
                    "odds_valid_until": (freshness_at + IddaaOddsSnapshot.MAX_AGE).isoformat(),
                })

            if not qualified_for_event:
                status_counts[status] -= 1
                if status_counts[status] <= 0:
                    status_counts.pop(status, None)
                reason = (
                    "SIMULATION_DATA_REQUIRED" if had_incomplete_simulation
                    else "SIMULATION_CONFIDENCE_BELOW_MINIMUM" if had_robustness_failure
                    else "ROBUST_SIMULATION_EV_NOT_POSITIVE"
                    if had_robust_simulation_ev_failure
                    else "NO_MARKET_PASSED_ALL_GATES" if had_positive_ev_market
                    else "NO_POSITIVE_EXPECTED_VALUE"
                )
                status_counts[reason] = status_counts.get(reason, 0) + 1
                continue

            # Keep only one market per fixture so correlated markets from the
            # same event cannot crowd out independent opportunities.
            qualified_for_event.sort(
                key=lambda row: (
                    row["ensemble_floor"],
                    row["bootstrap_interval_95"][0],
                    row["stress_test_probability"],
                    row["probability"],
                    row["expected_value_per_unit"],
                ),
                reverse=True,
            )
            candidates.append(qualified_for_event[0])
        candidates.sort(
            key=lambda row: (
                row["ensemble_floor"],
                row["bootstrap_interval_95"][0],
                row["stress_test_probability"],
                row["probability"],
                row["expected_value_per_unit"],
            ),
            reverse=True,
        )
        return status_counts, candidates

    def run(self) -> dict[str, Any]:
        ensure_runtime_directories()
        self.analysis_error_details = []
        run_started = time.monotonic()
        now = datetime.now(timezone.utc)
        _progress(
            "run_started", at=now.isoformat(),
            min_data_quality=self.config.min_data_quality,
            min_pick_probability=self.config.min_pick_probability,
            monte_carlo=self.config.monte_carlo_runs,
            stress=self.config.stress_runs,
            bootstrap=self.config.bootstrap_runs,
            active_calibrators=len(self.active_calibrators),
        )
        own_client = self.client is None
        if own_client:
            from scripts.sportscore_client import SportScoreClient
            # The production run uses a smaller retry ceiling than the generic
            # client default so a rate-limited endpoint cannot stall the batch.
            client = SportScoreClient(
                timeout=self.config.api_timeout_seconds,
                max_retries=2,
            )
        else:
            client = self.client

        football: list[dict[str, Any]] = []
        basketball: list[dict[str, Any]] = []
        fixture_counts = {"football": 0, "basketball": 0}
        blocked = errors = saved = already_recorded = 0
        source_errors: list[str] = []
        if self.calibration_state_warning:
            source_errors.append(self.calibration_state_warning)
        odds_warning: str | None = None
        odds_snapshot: IddaaOddsSnapshot | None = None
        direct_snapshot: IddaaOddsSnapshot | None = None
        iddaa_event_link_stats: dict[str, int] = {}
        odds_provider_stats: dict[str, Any] | None = None
        iddaa_results_client: IddaaComClient | None = None

        try:
            # Keep saved forecasts immutable, but review their current market odds.
            list_records = getattr(self.predictions, "list_records", None)
            existing_prediction_rows = list_records() if callable(list_records) else []
            identity_cache_loader = getattr(client, "set_known_fixture_identities", None)
            if callable(identity_cache_loader):
                cached_identity_count, ambiguous_identity_count = identity_cache_loader(
                    existing_prediction_rows
                )
                _progress(
                    "fixture_identity_cache_loaded",
                    prediction_records=len(existing_prediction_rows),
                    reusable_exact_ids=cached_identity_count,
                    ambiguous_exact_events=ambiguous_identity_count,
                )

            # Fetch each SportScore fixture list once and share the same IDs
            # between odds joining and the subsequent modelling pass.
            upcoming_by_sport: dict[str, list[Fixture] | None] = {
                "football": None,
                "basketball": None,
            }
            for sport in ("football", "basketball"):
                service = (
                    FootballDataService(client)
                    if sport == "football"
                    else BasketballDataService(client)
                )
                feed_started = time.monotonic()
                _progress("fixture_feed_started", sport=sport)
                try:
                    upcoming = service.upcoming(
                        now.date(), (now + timedelta(days=7)).date()
                    )
                    upcoming_by_sport[sport] = upcoming
                    fixture_counts[sport] = len(upcoming)
                    _progress(
                        "fixture_feed_completed", sport=sport, fixtures=len(upcoming),
                        duration_seconds=round(time.monotonic() - feed_started, 2),
                    )
                except Exception as exc:
                    source_errors.append(
                        f"{sport}: {type(exc).__name__}: {str(exc)[:300]}"
                    )
                    _progress(
                        "fixture_feed_failed", sport=sport,
                        error=f"{type(exc).__name__}: {str(exc)[:180]}",
                        duration_seconds=round(time.monotonic() - feed_started, 2),
                    )

            available_sports = [
                sport for sport, rows in upcoming_by_sport.items()
                if rows is not None
            ]
            all_fixtures = [
                fixture
                for rows in upcoming_by_sport.values()
                if rows is not None
                for fixture in rows
            ]

            def load_manual_snapshot() -> IddaaOddsSnapshot | None:
                nonlocal odds_warning
                try:
                    return IddaaOddsStore(IDDAA_ODDS_FILE).load_optional(now=now)
                except DataValidationError as exc:
                    odds_warning = (
                        (odds_warning + " | ") if odds_warning else ""
                    ) + f"Manuel iddaa.com snapshot geçersiz: {str(exc)[:180]}"
                    return None

            _progress(
                "odds_fetch_started", fixtures=len(all_fixtures),
                source="iddaa.com:sportsbookv2",
            )
            odds_started = time.monotonic()
            direct_snapshot: IddaaOddsSnapshot | None = None
            league_map: dict[str, str] = dict(IddaaComOddsProvider.DEFAULT_LEAGUE_ALIASES)
            try:
                iddaa_client = IddaaComClient(
                    timeout=self.config.api_timeout_seconds,
                    max_retries=1,
                )
                try:
                    league_map.update(IddaaComOddsProvider.parse_league_map(
                        self.config.iddaa_com_league_map_json
                    ))
                    team_map = IddaaComOddsProvider.parse_team_map(
                        self.config.iddaa_com_team_map_json
                    )
                    provider = IddaaComOddsProvider(
                        iddaa_client,
                        league_map=league_map,
                        team_map=team_map,
                    )
                    supplemental_fixtures, supplemental_stats = (
                        provider.discover_mbs_one_fixtures(
                            client,
                            all_fixtures,
                            now=now,
                            start_date=now.date(),
                            end_date=(now + timedelta(days=7)).date(),
                        )
                    )
                    combined_fixtures = [*all_fixtures, *supplemental_fixtures]
                    direct_snapshot, odds_provider_stats = provider.fetch_for_fixtures(
                        combined_fixtures, now=datetime.now(timezone.utc)
                    )
                    # Persist bounded, structured join diagnostics separately from
                    # the Telegram/report summary so unresolved identities can be
                    # investigated without truncating the evidence.
                    try:
                        diagnostics_path = Path("reports") / "iddaa_matching_latest.json"
                        diagnostics_path.parent.mkdir(parents=True, exist_ok=True)
                        diagnostics_path.write_text(
                            json.dumps(
                                {
                                    "generated_at": datetime.now(timezone.utc).isoformat(),
                                    "source": "iddaa.com:sportsbookv2",
                                    "discovery": supplemental_stats,
                                    "odds_matching": odds_provider_stats,
                                },
                                ensure_ascii=False,
                                indent=2,
                                sort_keys=True,
                            ) + "\n",
                            encoding="utf-8",
                        )
                    except (OSError, TypeError, ValueError) as diagnostics_error:
                        _progress(
                            "iddaa_diagnostics_write_failed",
                            error=f"{type(diagnostics_error).__name__}: {str(diagnostics_error)[:160]}",
                        )
                    # Add iddaa-sourced fixtures to the analysis batch only after
                    # the direct provider fetch succeeds. Their IDs remain in the
                    # iddaa.com namespace; team histories are retrieved by exact
                    # SportScore search slugs and still pass the normal quality gate.
                    all_fixtures = combined_fixtures
                    for supplemental_fixture in supplemental_fixtures:
                        sport_rows = upcoming_by_sport.get(supplemental_fixture.sport)
                        if sport_rows is None:
                            sport_rows = []
                            upcoming_by_sport[supplemental_fixture.sport] = sport_rows
                        sport_rows.append(supplemental_fixture)
                        fixture_counts[supplemental_fixture.sport] += 1
                    available_sports = [
                        sport for sport, rows in upcoming_by_sport.items()
                        if rows is not None
                    ]
                    _progress(
                        "iddaa_supplemental_fixtures_discovered",
                        created=len(supplemental_fixtures),
                        stats=supplemental_stats,
                    )
                finally:
                    iddaa_client.close()

                _progress(
                    "odds_fetch_completed",
                    source="iddaa.com:sportsbookv2",
                    fixtures_priced=odds_provider_stats.get("fixtures_priced", 0),
                    events_returned=odds_provider_stats.get("events_returned", 0),
                    identity_matches=odds_provider_stats.get("events_identity_matched", 0),
                    mbs_not_one=odds_provider_stats.get("events_mbs_not_one", 0),
                    mbs_not_one_identity_matched=odds_provider_stats.get("events_mbs_not_one_identity_matched", 0),
                    mbs_one=odds_provider_stats.get("events_mbs_one", 0),
                    mbs_one_join_rate=odds_provider_stats.get("mbs_one_identity_match_rate", 0),
                    team_name_mismatches=odds_provider_stats.get("team_name_mismatches", 0),
                    competition_mismatches=odds_provider_stats.get("competition_mismatches", 0),
                    kickoff_mismatches=odds_provider_stats.get("kickoff_mismatches", 0),
                    ambiguous_events=odds_provider_stats.get("ambiguous_events_skipped", 0),
                    team_aliases=odds_provider_stats.get("team_aliases_applied", 0),
                    iddaa_supplemental_fixtures=len(supplemental_fixtures),
                    market_timestamp_available=odds_provider_stats.get("market_timestamp_available", False),
                    duration_seconds=round(time.monotonic() - odds_started, 2),
                )
                source_timestamp_warning = (
                    "HTTP Last-Modified bookmaker güncelleme zamanı doğrulandı; 15 dakikalık tazelik kontrolü kaynak zamanına uygulanıyor."
                    if (
                        odds_provider_stats.get("source_timestamp_verified") is True
                        or odds_provider_stats.get("market_timestamp_available") is True
                    )
                    else (
                        "Bookmaker Last-Modified zamanı yok; HTTP yanıt yakalama kanıtı doğrulandı. "
                        "15 dakikalık kapı yanıt yakalama zamanına uygulanır; market değişim zamanı iddia edilmez."
                        if odds_provider_stats.get("response_capture_verified") is True
                        else "Kaynak güncelleme zamanı ve HTTP yanıt yakalama tazeliği doğrulanamadı; EV/oynanabilir aday kapalı."
                    )
                )
                odds_warning = (
                    "Doğrudan iddaa.com fiyat eşleştirme özeti: "
                    f"{odds_provider_stats.get('fixtures_priced', 0)}/"
                    f"{odds_provider_stats.get('fixtures_considered', 0)} fikstür fiyatlandı; "
                    f"{odds_provider_stats.get('events_returned', 0)} etkinlik döndü; "
                    f"{odds_provider_stats.get('events_identity_matched', 0)} tam kimlik eşleşmesi; "
                    f"{odds_provider_stats.get('events_mbs_not_one', 0)} MBS=1 olmadığı için fiyatlamadan elendi; "
                    f"{odds_provider_stats.get('events_mbs_not_one_identity_matched', 0)} MBS=1 dışı etkinlik kesin maç kimliğiyle bulundu ama fiyatı güvenlik gereği kullanılmadı; "
                    f"{odds_provider_stats.get('events_mbs_one', 0)} MBS=1 etkinlikten "
                    f"{odds_provider_stats.get('events_identity_matched', 0)} tam kimlik eşleşmesi; "
                    f"{len(supplemental_fixtures)} iddaa kaynaklı ek fikstür oluşturuldu; "
                    f"{supplemental_stats.get('search_requests', 0)} SportScore takım araması; "
                    f"{supplemental_stats.get('search_budget_exhausted', 0)} arama bütçesi nedeniyle atlanan takım sorgusu; "
                    f"{supplemental_stats.get('search_results_resolved', 0)} takım slug eşleşmesi bulundu; "
                    f"{supplemental_stats.get('search_results_unresolved', 0)} takım araması slug bulamadı; "
                    f"{supplemental_stats.get('missing_home_slug', 0)} ev sahibi ve "
                    f"{supplemental_stats.get('missing_away_slug', 0)} deplasman slug'ı bulunamadı; "
                    f"slug bulunamayan takım örnekleri: {supplemental_stats.get('unresolved_team_samples', [])[:15]}; "
                    f"slug araması başarısız etkinlik örnekleri: {supplemental_stats.get('skipped_samples', [])[:15]}; "
                    f"arama hataları: {supplemental_stats.get('search_errors', [])[:8]}; "
                    f"{odds_provider_stats.get('team_name_mismatches', 0)} gerçek takım adı uyuşmazlığı; "
                    f"{odds_provider_stats.get('events_without_fixture_at_kickoff', 0)} etkinlikte aynı saatte SportScore fikstürü yok; "
                    f"{odds_provider_stats.get('events_without_competition_fixture_at_kickoff', 0)} etkinlikte aynı saat/lig fikstürü yok; "
                    f"{odds_provider_stats.get('competition_mismatches', 0)} lig ve "
                    f"{odds_provider_stats.get('kickoff_mismatches', 0)} başlama zamanı uyuşmazlığı; "
                    f"{odds_provider_stats.get('ambiguous_events_skipped', 0)} belirsiz eşleşme atlandı; "
                    f"{odds_provider_stats.get('team_aliases_applied', 0)} açık takım alias'ı kullanıldı. "
                    f"{source_timestamp_warning} "
                    f"Örnek lig uyuşmazlıkları: {odds_provider_stats.get('competition_mismatch_samples', [])[:3]}; "
                    f"örnek takım uyuşmazlıkları: {odds_provider_stats.get('team_name_mismatch_samples', [])[:10]}; "
                    "Ayrıntılı, yapılandırılmış eşleşme teşhisi: reports/iddaa_matching_latest.json. "
                    f"eşlenmeyen ligler: {odds_provider_stats.get('unmapped_competitions', [])[:8]}."
                )
                if not direct_snapshot.fixtures:
                    manual_snapshot = load_manual_snapshot()
                    if manual_snapshot is not None:
                        odds_snapshot = manual_snapshot
                        odds_warning += " Doğrudan akışta eşleşme bulunmadığı için taze manuel iddaa.com snapshot kullanıldı."
                    else:
                        odds_snapshot = direct_snapshot
                        odds_warning += " Eşleşen MBS=1 fiyat yok; EV/value kapalı kalacak."
                else:
                    odds_snapshot = direct_snapshot
            except Exception as exc:
                _progress(
                    "odds_fetch_failed",
                    source="iddaa.com:sportsbookv2",
                    error=f"{type(exc).__name__}: {str(exc)[:180]}",
                    duration_seconds=round(time.monotonic() - odds_started, 2),
                )
                safe_error_detail = f"{type(exc).__name__}: {str(exc)[:180]}"
                odds_warning = (
                    "Doğrudan iddaa.com oran akışı başarısız "
                    f"({safe_error_detail}); taze manuel iddaa.com snapshot yedek olarak deneniyor."
                )
                odds_snapshot = load_manual_snapshot()

            if not available_sports:
                raise RuntimeError(
                    "SportScore fikstürleri ve iddaa.com MBS=1 ek fikstürleri alınamadı: "
                    + "; ".join(source_errors)
                )

            if odds_snapshot is None:
                fallback_note = (
                    "iddaa.com oranı yok; EV hesaplanmayacak ve kayıtlar ODDS_REQUIRED kalacak."
                )
                odds_warning = (
                    f"{odds_warning} {fallback_note}" if odds_warning else fallback_note
                )
            elif not odds_snapshot.fixtures:
                fallback_note = "iddaa.com snapshot boş; EV hesaplanmayacak."
                odds_warning = (
                    f"{odds_warning} {fallback_note}" if odds_warning else fallback_note
                )

            research_summary: dict[str, Any] = {
                "status": "SKIPPED",
                "fixtures_total": len({fixture.identity for fixture in all_fixtures}),
                "fixtures_cached_fresh": 0,
                "fixtures_submitted_to_search": 0,
                "fixtures_with_cited_sources": 0,
                "fixtures_without_citations": len({fixture.identity for fixture in all_fixtures}),
                "fixtures_not_processed": len({fixture.identity for fixture in all_fixtures}),
                "requests_attempted": 0,
                "requests_succeeded": 0,
                "search_queries_count": 0,
                "source_count": 0,
                "provider_errors": 0,
                "provider_error_codes": {},
                "max_requests_per_run": self.config.gemini_research_max_requests,
                "grounding_cost_note": (
                    "Google Gemini 3 Search grounding her üretilen Search sorgusu başına ücretlendirme yapabilir; "
                    "istek sınırı faturalandırılabilir sorgu sayısını sabitlemez."
                ),
            }
            _progress(
                "match_research_started",
                fixtures=len(all_fixtures),
                batch_size=self.config.gemini_research_batch_size,
                max_requests=self.config.gemini_research_max_requests,
                enabled=self.config.gemini_research_enabled,
            )
            research_started = time.monotonic()
            researcher: GeminiSearchResearcher | None = None
            try:
                researcher = GeminiSearchResearcher(
                    self.config.gemini_api_key,
                    model=self.config.gemini_model,
                    timeout=self.config.gemini_research_timeout_seconds,
                    batch_size=self.config.gemini_research_batch_size,
                    max_requests=self.config.gemini_research_max_requests,
                    cache_hours=self.config.gemini_research_cache_hours,
                    max_retries=1,
                )
                research_summary = researcher.research_fixtures(
                    all_fixtures,
                    now=now,
                    store_path=DATA_DIR / "match_research.jsonl",
                    reports_dir=REPORTS_DIR,
                    enabled=self.config.gemini_research_enabled,
                )
                _progress(
                    "match_research_completed",
                    status=research_summary.get("status"),
                    fixtures=research_summary.get("fixtures_total"),
                    cached=research_summary.get("fixtures_cached_fresh"),
                    submitted=research_summary.get("fixtures_submitted_to_search"),
                    cited=research_summary.get("fixtures_with_cited_sources"),
                    no_citations=research_summary.get("fixtures_without_citations"),
                    requests=research_summary.get("requests_attempted"),
                    queries=research_summary.get("search_queries_count"),
                    provider_errors=research_summary.get("provider_errors"),
                    duration_seconds=round(time.monotonic() - research_started, 2),
                )
            except Exception as research_error:
                research_summary["status"] = "FAILED"
                research_summary["provider_errors"] = int(research_summary.get("provider_errors", 0)) + 1
                research_summary["provider_error_codes"] = {
                    "RESEARCH_STAGE_ERROR": 1,
                }
                research_summary["error"] = (
                    f"{type(research_error).__name__}: {str(research_error)[:180]}"
                )
                _progress(
                    "match_research_failed",
                    error=research_summary["error"],
                    duration_seconds=round(time.monotonic() - research_started, 2),
                )
            finally:
                if researcher is not None:
                    try:
                        researcher.close()
                    except Exception as close_error:
                        _progress(
                            "match_research_close_failed",
                            error=f"{type(close_error).__name__}: {str(close_error)[:120]}",
                        )

            odds_snapshot_used_any = False
            for sport in ("football", "basketball"):
                fixtures_for_sport = upcoming_by_sport[sport]
                if fixtures_for_sport is None:
                    continue
                analysis_odds_snapshot = odds_snapshot
                if analysis_odds_snapshot is not None and not analysis_odds_snapshot.is_fresh():
                    analysis_odds_snapshot = None
                    odds_warning = (
                        (odds_warning + " | ") if odds_warning else ""
                    ) + "iddaa.com snapshot 15 dakikalık gözlem süresini aştı; bu spor için odds/EV kapatıldı."
                    _progress("odds_snapshot_expired", sport=sport)
                if analysis_odds_snapshot is not None and analysis_odds_snapshot.fixtures:
                    odds_snapshot_used_any = True
                analysis_started = time.monotonic()
                _progress(
                    "sport_analysis_dispatch", sport=sport,
                    fixtures=len(fixtures_for_sport),
                    odds_available=bool(analysis_odds_snapshot and analysis_odds_snapshot.fixtures),
                )
                try:
                    items, count, blocked_count, saved_count, duplicate_count = self._analyze_sport(
                        sport,
                        client,
                        now,
                        odds_snapshot=analysis_odds_snapshot,
                        fixtures=fixtures_for_sport,
                        clock=lambda: datetime.now(timezone.utc),
                        competition_aliases=league_map,
                    )
                    fixture_counts[sport] = count
                    blocked += blocked_count
                    saved += saved_count
                    already_recorded += duplicate_count
                    errors += sum(
                        1 for item in items
                        if item.get("decision") == "ANALİZ HATASI"
                    )
                    (football if sport == "football" else basketball).extend(items)
                    _progress(
                        "sport_analysis_dispatch_completed", sport=sport,
                        duration_seconds=round(time.monotonic() - analysis_started, 2),
                    )
                except Exception as exc:
                    _progress(
                        "sport_analysis_dispatch_failed", sport=sport,
                        error=f"{type(exc).__name__}: {str(exc)[:180]}",
                        duration_seconds=round(time.monotonic() - analysis_started, 2),
                    )
                    source_errors.append(
                        f"{sport} analiz hattı: {type(exc).__name__}: {str(exc)[:300]}"
                    )

            report_time = datetime.now(timezone.utc)
            generated_at = report_time.isoformat()
            if direct_snapshot is not None:
                try:
                    current_prediction_rows = self.predictions.list_records()
                    iddaa_event_link_stats = IddaaEventLinkStore(
                        IDDAA_EVENT_LINKS_FILE
                    ).append_for_predictions(
                        current_prediction_rows,
                        direct_snapshot,
                        linked_at=report_time,
                    )
                    _progress("iddaa_event_links_persisted", **iddaa_event_link_stats)
                    if iddaa_event_link_stats.get("conflicts_quarantined", 0):
                        source_errors.append(
                            "iddaa.com exact event link conflict quarantined: "
                            f"{iddaa_event_link_stats['conflicts_quarantined']}"
                        )
                except Exception as exc:
                    iddaa_event_link_stats = {
                        "predictions_checked": 0,
                        "exact_links_appended": 0,
                        "already_linked": 0,
                        "conflicts_quarantined": 0,
                        "invalid_predictions_skipped": 0,
                    }
                    source_errors.append(
                        f"iddaa.com event link ledger: {type(exc).__name__}: {str(exc)[:180]}"
                    )
                    _progress("iddaa_event_link_persistence_failed",
                              error=f"{type(exc).__name__}: {str(exc)[:160]}")
            bet_status_counts, bet_candidates = self._build_bet_opportunity_summary(
                football + basketball,
                self.config.min_pick_probability,
                self.config.min_data_quality,
                now=report_time,
            )
            statistical_report = self._statistical_report(
                football,
                basketball,
                generated_at,
                self.config.min_data_quality,
                self.config.min_pick_probability,
                odds_available=odds_snapshot_used_any,
                odds_source=odds_snapshot.source if odds_snapshot_used_any and odds_snapshot else None,
                odds_parity_verified=(
                    odds_snapshot.parity_verified if odds_snapshot_used_any and odds_snapshot else None
                ),
                odds_provider_stats=odds_provider_stats,
                bet_status_counts=bet_status_counts,
                bet_candidates=bet_candidates,
            )
            if self.pipeline is None:
                self.pipeline = DailyIntegrationPipeline(
                    gemini_key=self.config.gemini_api_key,
                    telegram_token=self.config.telegram_bot_token,
                    telegram_chat_id=self.config.telegram_chat_id,
                    timeout=self.config.api_timeout_seconds,
                )
            _progress("integration_pipeline_started")
            integration_started = time.monotonic()
            iddaa_results_client = IddaaComClient(
                timeout=min(self.config.api_timeout_seconds, 10),
                max_retries=0,
            )
            integration = self.pipeline.run(
                statistical_report=statistical_report,
                sportscore_client=client,
                iddaa_results_client=iddaa_results_client,
                match_research_summary=research_summary,
                start_date=(now.date() - timedelta(days=7)).isoformat(),
                end_date=now.date().isoformat(),
                generated_at=generated_at,
                football_fixtures=fixture_counts["football"],
                basketball_fixtures=fixture_counts["basketball"],
                eligible=sum(
                    1 for item in football + basketball if item.get("probabilities")
                ),
                blocked_quality=blocked,
                analysis_errors=errors,
                saved_predictions=saved,
                already_recorded_predictions=already_recorded,
                simulation_runs={
                    "monte_carlo": sum(
                        item.get("monte_carlo", {}).get("runs", 0)
                        for item in football + basketball
                    ),
                    "stress_test": sum(
                        item.get("stress_test", {}).get("runs", 0)
                        for item in football + basketball
                    ),
                    "bootstrap": sum(
                        item.get("bootstrap", {}).get("runs", 0)
                        for item in football + basketball
                    ),
                },
                source_errors=source_errors + ([odds_warning] if odds_warning else []),
                iddaa_event_link_stats=iddaa_event_link_stats,
                minimum_data_quality=self.config.min_data_quality,
                minimum_pick_probability=self.config.min_pick_probability,
                odds_snapshot_captured_at=(
                    odds_snapshot.captured_at.isoformat()
                    if odds_snapshot else None
                ),
                odds_source=odds_snapshot.source if odds_snapshot else None,
                odds_parity_verified=(
                    odds_snapshot.parity_verified if odds_snapshot else None
                ),
                analysis_error_details=self.analysis_error_details,
                bet_status_counts=bet_status_counts,
                bet_candidates=bet_candidates,
            )
            _progress(
                "integration_pipeline_completed",
                duration_seconds=round(time.monotonic() - integration_started, 2),
                telegram_status=getattr(integration.get("telegram"), "status", None)
                if not isinstance(integration.get("telegram"), dict)
                else integration.get("telegram", {}).get("status"),
            )
            _progress(
                "run_completed",
                fixtures=fixture_counts,
                blocked_quality=blocked,
                analysis_errors=errors,
                saved_predictions=saved,
                duration_seconds=round(time.monotonic() - run_started, 2),
            )
            return {
                "status": "SUCCEEDED",
                "fixtures": fixture_counts,
                "blocked_quality": blocked,
                "analysis_errors": errors,
                "saved_predictions": saved,
                "already_recorded_predictions": already_recorded,
                "simulation_runs": {
                    "monte_carlo": sum(
                        item.get("monte_carlo", {}).get("runs", 0)
                        for item in football + basketball
                    ),
                    "stress_test": sum(
                        item.get("stress_test", {}).get("runs", 0)
                        for item in football + basketball
                    ),
                    "bootstrap": sum(
                        item.get("bootstrap", {}).get("runs", 0)
                        for item in football + basketball
                    ),
                },
                "source_errors": source_errors + ([odds_warning] if odds_warning else []),
                "odds_snapshot_captured_at": (
                    odds_snapshot.captured_at.isoformat()
                    if odds_snapshot else None
                ),
                "odds_source": odds_snapshot.source if odds_snapshot else None,
                "odds_parity_verified": (
                    odds_snapshot.parity_verified if odds_snapshot_used_any and odds_snapshot else None
                ),
                "odds_provider_stats": odds_provider_stats,
                "match_research_summary": research_summary,
                "bet_status_counts": bet_status_counts,
                "bet_candidates": bet_candidates,
                "analysis_error_details": list(self.analysis_error_details),
                "integration": integration,
            }
        except Exception as exc:
            _progress(
                "run_failed",
                error=f"{type(exc).__name__}: {str(exc)[:220]}",
                duration_seconds=round(time.monotonic() - run_started, 2),
            )
            raise
        finally:
            if iddaa_results_client is not None:
                _progress("iddaa_results_client_closing")
                iddaa_results_client.close()
            if own_client:
                _progress("sportscore_client_closing")
                client.close()
            _progress(
                "run_finalized",
                duration_seconds=round(time.monotonic() - run_started, 2),
            )
