"""End-to-end V8 daily sports analysis orchestration."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import math
from statistics import mean, stdev
import time
from typing import Any, Mapping

from .config import EngineConfig, IDDAA_ODDS_FILE, PREDICTIONS_FILE, ensure_runtime_directories
from .data.basketball import BasketballDataService
from .data.football import FootballDataService
from .data.quality import TeamHistoryQuality, assess_data_quality
from .data.odds import IddaaOddsSnapshot, IddaaOddsStore
from .data.iddaa_com import IddaaComClient, IddaaComOddsProvider
from .errors import DataValidationError, PersistenceError
from .integrations.pipeline import DailyIntegrationPipeline
from .models.basketball import BasketballPredictionModel
from .models.football import FootballPredictionModel
from .schemas import Fixture
from .simulation.basketball import BasketballSimulationEngine
from .simulation.football import FootballSimulationEngine
from .storage.predictions import PredictionStore, _bet_assessment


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
        fixtures: list[Fixture] | None = None,
    ) -> tuple[list[dict[str, Any]], int, int, int, int]:
        service = FootballDataService(client) if sport == "football" else BasketballDataService(client)
        fixtures = (
            fixtures
            if fixtures is not None
            else service.upcoming(now.date(), (now + timedelta(days=7)).date())
        )
        results: list[dict[str, Any]] = []
        blocked = errors = saved = already_recorded = 0
        sport_started = time.monotonic()
        _progress("sport_analysis_started", sport=sport, fixtures=len(fixtures))
        model = FootballPredictionModel() if sport == "football" else BasketballPredictionModel()
        model_version = model.VERSION
        simulator = FootballSimulationEngine() if sport == "football" else BasketballSimulationEngine()

        history_cache: dict[str, list[dict[str, Any]] | Exception] = {}
        existing_identity_keys, existing_event_keys = self.predictions.existing_prediction_keys()
        prediction_profile = "default"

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
                if fixture.kickoff <= now:
                    continue

                # Check immutable prediction keys before any provider team-history
                # request. Existing matches must not trigger duplicate data pulls
                # or be recalculated. A changed model VERSION still gets a fresh run.
                identity_key = (fixture.identity, prediction_profile, model_version)
                event_key = self.predictions.event_key_for_fixture(
                    fixture, prediction_profile, model_version
                )
                if identity_key in existing_identity_keys or event_key in existing_event_keys:
                    already_recorded += 1
                    results.append({
                        "fixture": fixture,
                        "decision": "TAHMİN ZATEN KAYITLI",
                        "model_version": model_version,
                        "simulation_skipped": (
                            "Aynı maç/profil/model sürümü değişmez kayıt olarak mevcut."
                        ),
                        "bet_assessment": {
                            "status": "EXISTING_IMMUTABLE_RECORD_NOT_REASSESSED"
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

                # Do not spend 800,000 simulation draws again on an immutable prediction.
                simulation_started = time.monotonic()
                _progress(
                    "simulation_started", sport=sport,
                    event=f"{fixture.home_name} - {fixture.away_name}",
                    monte_carlo=self.config.monte_carlo_runs,
                    stress=self.config.stress_runs,
                    bootstrap=self.config.bootstrap_runs,
                )
                simulation = simulator.run(
                    prediction, home_scored=hs, home_conceded=hc,
                    away_scored=aws, away_conceded=awc,
                    seed=self.config.random_seed,
                    monte_carlo_runs=self.config.monte_carlo_runs,
                    stress_runs=self.config.stress_runs,
                    bootstrap_runs=self.config.bootstrap_runs,
                )
                _progress(
                    "simulation_completed", sport=sport,
                    event=f"{fixture.home_name} - {fixture.away_name}",
                    duration_seconds=round(time.monotonic() - simulation_started, 2),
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
                        odds_source=(
                            odds_snapshot.source if odds_snapshot is not None
                            else "no_odds"
                        ),
                        odds_parity_verified=(
                            odds_snapshot.parity_verified
                            if odds_snapshot is not None else False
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
                    "odds_quotes": matching_odds,
                    "odds_source": odds_snapshot.source if odds_snapshot else None,
                    "odds_parity_verified": (
                        odds_snapshot.parity_verified if odds_snapshot else None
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
        generated_at: str, minimum_data_quality: int = 80,
        minimum_pick_probability: float = 0.70,
        odds_available: bool = False,
        odds_source: str | None = None,
        odds_parity_verified: bool | None = None,
        odds_provider_stats: Mapping[str, Any] | None = None,
        existing_odds_review: Mapping[str, Any] | None = None,
        bet_status_counts: Mapping[str, int] | None = None,
        bet_candidates: list[dict[str, Any]] | None = None,
    ) -> str:
        if odds_provider_stats is not None:
            priced = int(odds_provider_stats.get("fixtures_priced", 0) or 0)
            considered = int(odds_provider_stats.get("fixtures_considered", 0) or 0)
            percent = priced / considered if considered else 0.0
            odds_note = (
                f"Doğrudan iddaa.com akışı: {priced}/{considered} fikstür fiyatlandı "
                f"({percent:.1%}); yalnızca kesin maç/pazar eşleşmesi kullanılır."
            )
        elif odds_available and odds_parity_verified is False:
            odds_note = "iddaa.com fiyat kaynağı doğrulanmadı; EV/value hesabı kapalı."
        elif odds_available:
            odds_note = "iddaa.com oran snapshot yüklendi; yalnızca birebir maç ve pazar eşleşmesi kullanıldı."
        else:
            odds_note = "Kullanılabilir iddaa.com oran snapshot bulunamadı; EV hesaplanmadı."
        lines = [
            "# QUANTITATIVE RISK ENGINE V8.0", "",
            f"- Zaman: {generated_at}",
            f"- Minimum veri kalitesi eşiği: {minimum_data_quality}/100",
            f"- Minimum model olasılığı eşiği: {minimum_pick_probability:.0%}",
            f"- Oran durumu: {odds_note}",
            f"- Oran verisi kaynağı: {odds_source or 'YOK'}",
            f"- iddaa.com fiyat paritesi: {'DOĞRULANDI' if odds_parity_verified is True else 'DOĞRULANMADI — EV/value kapalı' if odds_parity_verified is False else 'UYGULANAMAZ'}",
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
                f"- MBS=1 olmayan etkinlik: {stats.get('events_mbs_not_one', 0)}",
                f"- Takım/lig/saat ile kimliği eşleşen etkinlik: {stats.get('events_identity_matched', 0)}",
                f"- Kullanılabilir fiyatı eşleşen fikstür: {stats.get('fixtures_priced', 0)}",
                f"- Kullanılabilir pazar fiyatı: {stats.get('prices_mapped', 0)}",
                f"- Takım adı uyuşmazlığı: {stats.get('team_name_mismatches', stats.get('event_team_name_mismatch_skipped', 0))}",
                f"- Başlama zamanı uyuşmazlığı: {stats.get('kickoff_mismatches', stats.get('event_kickoff_mismatch_skipped', 0))}",
                f"- Güncellik nedeniyle atlanan market: {stats.get('stale_markets_skipped', 0)}",
                f"- Eşleşen etkinlikte kullanılabilir market bulunamadı: {stats.get('events_without_usable_markets', 0)}",
                f"- Eşleşmeyen lig adları (ilk 8): {stats.get('unmapped_competitions', [])[:8]}",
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
                if "reason" in item:
                    lines.append(f"- Açıklama: {item['reason']}")
                if item.get("odds_quotes"):
                    lines.append(f"- Kaynak oranları: {item['odds_quotes']}")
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
        if existing_odds_review is not None:
            review = existing_odds_review
            lines.extend([
                "## Önceden kayıtlı tahminlerin güncel iddaa.com oran kontrolü",
                f"- Güncel fikstür kimliğiyle doğrulanan mevcut tahmin: {review.get('eligible_records', 0)}",
                f"- Güncel iddaa.com fiyatı bulunan mevcut tahmin: {review.get('priced_records', 0)}",
                f"- Güncel fiyat bulunmayan mevcut tahmin: {review.get('odds_required', 0)}",
                f"- Kimliği/maç bilgisi doğrulanamayan kayıt: {review.get('identity_rejected', 0)}",
                f"- Veri kalitesi eşiğini geçemeyen kayıt: {review.get('quality_rejected', 0)}",
            ])
            for status, count in sorted((review.get("status_counts") or {}).items()):
                lines.append(f"- Yeniden değerlendirme {status}: {count}")
            for item in (review.get("reviews") or [])[:30]:
                fixture = item["fixture"]
                assessment = item["bet_assessment"]
                lines.extend([
                    f"### Güncel oran kontrolü: {fixture.home_name} - {fixture.away_name}",
                    f"- Karar: {assessment.get('status')}",
                    f"- Pazar: {assessment.get('market')}",
                    f"- Model olasılığı: {assessment.get('probability')}",
                    f"- iddaa.com oranı: {assessment.get('decimal_odds')}",
                    f"- EV/birim: {assessment.get('expected_value_per_unit')}",
                    f"- Oran zamanı: {item.get('odds_captured_at')}",
                ])
        if bet_status_counts is not None:
            lines.extend(["", "## Oynanabilir bahis adayı kontrolü"])
            if bet_status_counts:
                lines.extend(f"- {status}: {count}" for status, count in sorted(bet_status_counts.items()))
            if bet_candidates:
                for candidate in bet_candidates[:10]:
                    lines.append(
                        f"- ADAY (manuel kontrol): {candidate['home']} - {candidate['away']} | "
                        f"{candidate['market']} | P={candidate['probability']:.1%} | "
                        f"oran={candidate['decimal_odds']:.2f} | "
                        f"EV/birim={candidate['expected_value_per_unit']:.4f}"
                    )
            else:
                lines.append("- Bu çalıştırmada bütün güvenlik kapılarını geçen pozitif-EV adayı yok; sistem bahis önermiyor.")
        return "\n".join(lines) + "\n"

    def _reassess_existing_predictions(
        self, records: list[dict[str, Any]], fixtures: list[Fixture],
        odds_snapshot: IddaaOddsSnapshot | None,
    ) -> dict[str, Any]:
        """Re-evaluate immutable forecasts against fresh, exact iddaa.com prices."""
        now = datetime.now(timezone.utc)
        model_versions = {
            "football": FootballPredictionModel.VERSION,
            "basketball": BasketballPredictionModel.VERSION,
        }
        fixture_index: dict[str, list[Fixture]] = {}
        for fixture in fixtures:
            if fixture.kickoff > now:
                fixture_index.setdefault(fixture.identity, []).append(fixture)
        snapshot = odds_snapshot
        if (snapshot is None or getattr(snapshot, "bookmaker", "").casefold() != "iddaa.com" or not snapshot.is_fresh()):
            snapshot = None
        summary: dict[str, Any] = {
            "eligible_records": 0, "priced_records": 0, "odds_required": 0,
            "identity_rejected": 0, "quality_rejected": 0, "invalid_records": 0,
            "status_counts": {}, "reviews": [],
        }
        seen_prediction_ids: set[str] = set()
        def normalize(value: Any) -> str:
            return " ".join(str(value or "").strip().casefold().split())
        for record in records:
            if not isinstance(record, Mapping) or record.get("status") != "PENDING":
                continue
            sport = record.get("sport")
            if sport not in model_versions or record.get("profile", "default") != "default":
                continue
            if record.get("model_version") != model_versions[sport]:
                continue
            prediction_id = record.get("prediction_id")
            if isinstance(prediction_id, str):
                if prediction_id in seen_prediction_ids:
                    summary["invalid_records"] += 1
                    continue
                seen_prediction_ids.add(prediction_id)
            identity = record.get("fixture_identity")
            candidates = fixture_index.get(identity, []) if isinstance(identity, str) else []
            if len(candidates) != 1:
                summary["identity_rejected"] += 1
                continue
            fixture = candidates[0]
            try:
                stored_kickoff = datetime.fromisoformat(str(record["kickoff"]).replace("Z", "+00:00"))
                if stored_kickoff.tzinfo is None or stored_kickoff.utcoffset() is None:
                    raise ValueError("naive kickoff")
                kickoff_delta = abs((fixture.kickoff.astimezone(timezone.utc) - stored_kickoff.astimezone(timezone.utc)).total_seconds())
            except (KeyError, TypeError, ValueError):
                summary["identity_rejected"] += 1
                continue
            if (
                normalize(record.get("sport")) != normalize(fixture.sport)
                or normalize(record.get("home_name")) != normalize(fixture.home_name)
                or normalize(record.get("away_name")) != normalize(fixture.away_name)
                or normalize(record.get("competition")) != normalize(fixture.competition)
                or record.get("provider") != fixture.provider
                or str(record.get("provider_match_id", "")) != fixture.provider_match_id
                or kickoff_delta > 300
            ):
                summary["identity_rejected"] += 1
                continue
            quality = record.get("data_quality")
            try:
                quality_score = int(quality.get("score"))
            except (AttributeError, TypeError, ValueError):
                summary["quality_rejected"] += 1
                continue
            if not isinstance(quality, Mapping) or quality.get("eligible") is not True or quality_score < self.config.min_data_quality:
                summary["quality_rejected"] += 1
                continue
            probabilities = record.get("probabilities")
            if not isinstance(probabilities, Mapping) or not probabilities:
                summary["invalid_records"] += 1
                continue
            summary["eligible_records"] += 1
            prices = snapshot.lookup(fixture) if snapshot is not None else None
            if prices:
                summary["priced_records"] += 1
            else:
                summary["odds_required"] += 1
            try:
                assessment = _bet_assessment(
                    probabilities, prices, self.config.min_pick_probability,
                    odds_parity_verified=snapshot.parity_verified if snapshot is not None else True,
                )
            except (DataValidationError, TypeError, ValueError):
                summary["invalid_records"] += 1
                continue
            status = str(assessment.get("status", "UNKNOWN"))
            summary["status_counts"][status] = summary["status_counts"].get(status, 0) + 1
            if prices and snapshot is not None:
                summary["reviews"].append({
                    "fixture": fixture, "bet_assessment": assessment,
                    "odds_quotes": prices, "odds_source": snapshot.source,
                    "odds_captured_at": snapshot.captured_at.isoformat(),
                    "quality": quality_score, "model_version": record["model_version"],
                    "opportunity_source": "existing_prediction",
                })
        return summary

    @staticmethod
    def _build_bet_opportunity_summary(
        new_results: list[dict[str, Any]], existing_review: Mapping[str, Any],
    ) -> tuple[dict[str, int], list[dict[str, Any]]]:
        status_counts = {str(status): int(count) for status, count in (existing_review.get("status_counts") or {}).items()}
        candidates: list[dict[str, Any]] = []
        def collect(fixture: Fixture, assessment: Mapping[str, Any], *, source: str, quality: Any, odds_source: Any, odds_captured_at: Any, count_status: bool = True) -> None:
            status = str(assessment.get("status", "UNKNOWN"))
            if count_status:
                status_counts[status] = status_counts.get(status, 0) + 1
            probability = assessment.get("probability")
            decimal_odds = assessment.get("decimal_odds")
            expected_value = assessment.get("expected_value_per_unit")
            if (status != "VALUE_CANDIDATE_REVIEW" or assessment.get("probability_gate") != "PASS"
                or not isinstance(probability, (int, float)) or probability < 0.70
                or not isinstance(decimal_odds, (int, float))
                or not isinstance(expected_value, (int, float)) or expected_value <= 0):
                return
            candidates.append({
                "sport": fixture.sport, "home": fixture.home_name, "away": fixture.away_name,
                "competition": fixture.competition, "kickoff": fixture.kickoff.isoformat(),
                "market": assessment.get("market"), "probability": float(probability),
                "decimal_odds": float(decimal_odds), "edge": float(assessment["edge"]),
                "expected_value_per_unit": float(expected_value), "data_quality": quality,
                "source": source, "odds_source": odds_source, "odds_captured_at": odds_captured_at,
            })
        for item in new_results:
            fixture, assessment = item.get("fixture"), item.get("bet_assessment")
            if isinstance(fixture, Fixture) and isinstance(assessment, Mapping) and assessment.get("status") != "EXISTING_IMMUTABLE_RECORD_NOT_REASSESSED":
                collect(fixture, assessment, source="new_prediction", quality=item.get("quality"), odds_source=item.get("odds_source"), odds_captured_at=item.get("odds_captured_at"))
        for item in existing_review.get("reviews", []):
            fixture, assessment = item.get("fixture"), item.get("bet_assessment")
            if isinstance(fixture, Fixture) and isinstance(assessment, Mapping):
                collect(fixture, assessment, source="existing_prediction_reassessed", quality=item.get("quality"), odds_source=item.get("odds_source"), odds_captured_at=item.get("odds_captured_at"), count_status=False)
        candidates.sort(key=lambda row: (row["expected_value_per_unit"], row["probability"]), reverse=True)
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
        odds_warning: str | None = None
        odds_snapshot: IddaaOddsSnapshot | None = None
        odds_provider_stats: dict[str, Any] | None = None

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
            if not available_sports:
                raise RuntimeError(
                    "Futbol ve basketbol fikstür kaynaklarının ikisi de başarısız: "
                    + "; ".join(source_errors)
                )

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
            try:
                iddaa_client = IddaaComClient(
                    timeout=self.config.api_timeout_seconds,
                    max_retries=1,
                )
                try:
                    league_map = IddaaComOddsProvider.parse_league_map(
                        self.config.iddaa_com_league_map_json
                    )
                    team_map = IddaaComOddsProvider.parse_team_map(
                        self.config.iddaa_com_team_map_json
                    )
                    provider = IddaaComOddsProvider(
                        iddaa_client,
                        league_map=league_map,
                        team_map=team_map,
                    )
                    direct_snapshot, odds_provider_stats = provider.fetch_for_fixtures(
                        all_fixtures, now=datetime.now(timezone.utc)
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
                    team_name_mismatches=odds_provider_stats.get("team_name_mismatches", 0),
                    competition_mismatches=odds_provider_stats.get("competition_mismatches", 0),
                    kickoff_mismatches=odds_provider_stats.get("kickoff_mismatches", 0),
                    ambiguous_events=odds_provider_stats.get("ambiguous_events_skipped", 0),
                    team_aliases=odds_provider_stats.get("team_aliases_applied", 0),
                    market_timestamp_available=odds_provider_stats.get("market_timestamp_available", False),
                    duration_seconds=round(time.monotonic() - odds_started, 2),
                )
                odds_warning = (
                    "Doğrudan iddaa.com fiyat eşleştirme özeti: "
                    f"{odds_provider_stats.get('fixtures_priced', 0)}/"
                    f"{odds_provider_stats.get('fixtures_considered', 0)} fikstür fiyatlandı; "
                    f"{odds_provider_stats.get('events_returned', 0)} etkinlik döndü; "
                    f"{odds_provider_stats.get('events_identity_matched', 0)} tam kimlik eşleşmesi; "
                    f"{odds_provider_stats.get('events_mbs_not_one', 0)} MBS=1 olmadığı için atlandı; "
                    f"{odds_provider_stats.get('team_name_mismatches', 0)} gerçek takım adı uyuşmazlığı; "
                    f"{odds_provider_stats.get('events_without_fixture_at_kickoff', 0)} etkinlikte aynı saatte SportScore fikstürü yok; "
                    f"{odds_provider_stats.get('events_without_competition_fixture_at_kickoff', 0)} etkinlikte aynı saat/lig fikstürü yok; "
                    f"{odds_provider_stats.get('competition_mismatches', 0)} lig ve "
                    f"{odds_provider_stats.get('kickoff_mismatches', 0)} başlama zamanı uyuşmazlığı; "
                    f"{odds_provider_stats.get('ambiguous_events_skipped', 0)} belirsiz eşleşme atlandı; "
                    f"{odds_provider_stats.get('team_aliases_applied', 0)} açık takım alias'ı kullanıldı. "
                    "Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. "
                    f"Örnek lig uyuşmazlıkları: {odds_provider_stats.get('competition_mismatch_samples', [])[:3]}; "
                    f"örnek takım uyuşmazlıkları: {odds_provider_stats.get('team_name_mismatch_samples', [])[:3]}; "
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

            existing_odds_review = self._reassess_existing_predictions(existing_prediction_rows, all_fixtures, odds_snapshot)
            bet_status_counts, bet_candidates = self._build_bet_opportunity_summary(
                football + basketball, existing_odds_review
            )

            generated_at = now.isoformat()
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
                existing_odds_review=existing_odds_review,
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
            integration = self.pipeline.run(
                statistical_report=statistical_report,
                sportscore_client=client,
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
                "existing_odds_review": existing_odds_review,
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
            if own_client:
                _progress("sportscore_client_closing")
                client.close()
            _progress(
                "run_finalized",
                duration_seconds=round(time.monotonic() - run_started, 2),
            )
