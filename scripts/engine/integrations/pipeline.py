"""Coordinates settlement, learning, AI review, report persistence and Telegram delivery."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping

from ..config import (
    PREDICTIONS_FILE, SETTLEMENTS_FILE, PERFORMANCE_HISTORY_FILE,
    MODEL_STATE_FILE, REPORTS_DIR, IDDAA_EVENT_LINKS_FILE,
)
from ..learning import LearningEngine
from ..storage.settlements import SettlementStore
from ..storage.iddaa_event_links import IddaaEventLinkStore
from ..data.iddaa_results import IddaaComResultsProvider
from .ai import AIReviewResult, AIReviewService, GeminiClient
from .reporting import build_daily_report
from .telegram import TelegramClient



def _compact_match_result_preview(statistical_report: str, *, limit: int = 6) -> str:
    """Copy a small, deterministic 1X2 forecast preview into the daily/Telegram report."""
    if not isinstance(statistical_report, str) or limit < 1:
        return ""
    lines = statistical_report.splitlines()
    start = next(
        (index for index, line in enumerate(lines)
         if line.strip() == "## MAÇ SONUCU TAHMİNLERİ (1X2 — bahis önerisi değildir)"),
        None,
    )
    if start is None:
        return ""
    section: list[str] = []
    for line in lines[start:]:
        if section and line.startswith("## "):
            break
        section.append(line)
    if len(section) <= 1:
        return ""

    header = section[:4]
    forecast_lines = [
        line for line in section[4:]
        if line.startswith("- FUTBOL | ") or line.startswith("- BASKETBOL | ")
    ]
    high_confidence = [
        line for line in forecast_lines
        if "güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI" in line
    ]
    selected = high_confidence[:limit] if high_confidence else forecast_lines[:limit]
    if high_confidence:
        selection_note = (
            f"- Önizleme: %70 model ve tüm simülasyon kapılarını geçen "
            f"{len(high_confidence)} sonuçtan ilk {len(selected)} tanesi gösteriliyor."
        )
    else:
        selection_note = (
            "- Bu çalıştırmada tüm %70 model/simülasyon kapılarını geçen sonuç yok. "
            "Aşağıdakiler yalnızca en olası yön tahminleridir; bahis önerisi değildir."
        )
    return "\n".join([
        *header,
        selection_note,
        *selected,
        "- Tam maç listesi ve ayrıntılı olasılıklar: reports/v8_matches_latest.md",
    ])



def _reconciliation_window(
    predictions: list[dict[str, Any]],
    settled_ids: set[str],
    *,
    now: datetime,
    requested_start: date | str,
    requested_end: date | str,
    max_days: int = 90,
) -> tuple[str, str, dict[str, Any]]:
    """Build a bounded rolling result window that includes older unresolved predictions."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now timezone-aware olmalıdır.")
    if isinstance(max_days, bool) or not isinstance(max_days, int) or max_days < 1:
        raise ValueError("max_days pozitif tam sayı olmalıdır.")

    def as_date(value: date | str, label: str) -> date:
        if isinstance(value, datetime):
            if value.tzinfo is None or value.utcoffset() is None:
                raise ValueError(f"{label} datetime saat dilimli olmalıdır.")
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            return date.fromisoformat(value)
        raise ValueError(f"{label} geçerli bir tarih olmalıdır.")

    reference = now.astimezone(timezone.utc)
    requested_start_day = as_date(requested_start, "requested_start")
    requested_end_original = as_date(requested_end, "requested_end")
    requested_end_day = min(requested_end_original, reference.date())
    if requested_end_day < requested_start_day:
        raise ValueError("Sonuç tarih aralığı ters olamaz.")

    pending_dates: list[date] = []
    pending_past_count = 0
    for row in predictions:
        if not isinstance(row, dict) or row.get("prediction_id") in settled_ids:
            continue
        if row.get("sport") not in {"football", "basketball"}:
            continue
        raw_kickoff = row.get("kickoff")
        if not isinstance(raw_kickoff, str):
            continue
        try:
            kickoff = datetime.fromisoformat(raw_kickoff.replace("Z", "+00:00"))
        except ValueError:
            continue
        if kickoff.tzinfo is None or kickoff.utcoffset() is None:
            continue
        kickoff = kickoff.astimezone(timezone.utc)
        if kickoff > reference:
            continue
        pending_past_count += 1
        pending_dates.append(kickoff.date())

    rolling_floor = requested_end_day - timedelta(days=max_days - 1)
    earliest_pending = min(pending_dates) if pending_dates else None
    desired_start = min(
        requested_start_day,
        earliest_pending if earliest_pending is not None else requested_start_day,
    )
    effective_start = max(desired_start, rolling_floor)
    outside_window = sum(day < effective_start for day in pending_dates)
    return effective_start.isoformat(), requested_end_day.isoformat(), {
        "requested_start": requested_start_day.isoformat(),
        "requested_end": requested_end_original.isoformat(),
        "effective_start": effective_start.isoformat(),
        "effective_end": requested_end_day.isoformat(),
        "max_days": max_days,
        "window_days": (requested_end_day - effective_start).days + 1,
        "pending_past_kickoff_predictions": pending_past_count,
        "earliest_pending_kickoff_date": earliest_pending.isoformat() if earliest_pending else None,
        "pending_older_than_window": outside_window,
        "date_batch_limit_per_sport": 14,
        "date_batches_keep_latest_days": 7,
    }


class DailyIntegrationPipeline:
    """V8.0 post-analysis workflow; caller supplies the already-built Python report."""

    def __init__(self, *, gemini_key: str | None,
                 telegram_token: str | None, telegram_chat_id: str | None,
                 timeout: int = 20, gemini_model: str = "gemini-3.5-flash-lite",
                 predictions_path: str | Path = PREDICTIONS_FILE,
                 settlements_path: str | Path = SETTLEMENTS_FILE,
                 performance_path: str | Path = PERFORMANCE_HISTORY_FILE,
                 state_path: str | Path = MODEL_STATE_FILE,
                 iddaa_event_links_path: str | Path = IDDAA_EVENT_LINKS_FILE,
                 reports_dir: str | Path = REPORTS_DIR,
                 ai_service: AIReviewService | None = None,
                 telegram: TelegramClient | None = None):
        self.ai = ai_service or AIReviewService(
            # Gemini is optional commentary; one short attempt must never
            # delay the deterministic analysis, settlement or Telegram report.
            GeminiClient(
                gemini_key, model=gemini_model, timeout=min(timeout, 8), max_retries=0
            )
        )
        # Notification is best-effort after reports are persisted. Keep its
        # worst-case latency bounded so Telegram outages cannot stall V8.
        self.telegram = telegram or TelegramClient(
            telegram_token, telegram_chat_id,
            timeout=min(timeout, 10), max_attempts=2,
        )
        self.settlements = SettlementStore(predictions_path, settlements_path)
        self.learning = LearningEngine(
            predictions_path, settlements_path, performance_path, state_path
        )
        self.iddaa_event_links_path = Path(iddaa_event_links_path)
        self.reports_dir = Path(reports_dir)

    def run(self, *, statistical_report: str, sportscore_client: Any,
            start_date: date | str, end_date: date | str,
            iddaa_results_client: Any | None = None,
            match_research_summary: dict[str, Any] | None = None,
            generated_at: str, football_fixtures: int, basketball_fixtures: int,
            eligible: int, blocked_quality: int, analysis_errors: int,
            saved_predictions: int, already_recorded_predictions: int = 0,
            simulation_runs: dict[str, int] | None = None, instruction: str = "",
            source_errors: list[str] | None = None,
            minimum_data_quality: int = 75,
            minimum_pick_probability: float = 0.70,
            odds_snapshot_captured_at: str | None = None,
            odds_source: str | None = None,
            odds_parity_verified: bool | None = None,
            analysis_error_details: list[dict[str, Any]] | None = None,
            bet_status_counts: dict[str, int] | None = None,
            bet_candidates: list[dict[str, Any]] | None = None,
            competition_aliases: Mapping[str, str] | None = None,
            iddaa_event_link_stats: Mapping[str, Any] | None = None) -> dict[str, Any]:
        if not isinstance(statistical_report, str) or not statistical_report.strip():
            raise ValueError("Python istatistik raporu boş olamaz.")
        recommendation_errors: list[str] = []
        try:
            recommendation_recording = self.learning.record_recommendations(
                bet_candidates, recorded_at=generated_at
            )
        except Exception as exc:
            recommendation_recording = {"appended": 0, "skipped": len(bet_candidates or [])}
            recommendation_errors.append(
                f"Öneri performans kaydı: {type(exc).__name__}: {str(exc)[:180]}"
            )
        try:
            reference_time = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
            if reference_time.tzinfo is None or reference_time.utcoffset() is None:
                raise ValueError("generated_at must include a timezone")
            reference_time = reference_time.astimezone(timezone.utc)
        except (AttributeError, TypeError, ValueError):
            reference_time = datetime.now(timezone.utc)
        prediction_rows = self.settlements.predictions.list_records()
        existing_settled_ids = {
            row.get("prediction_id")
            for row in self.settlements.list_records()
            if isinstance(row.get("prediction_id"), str)
        }
        result_start, result_end, result_window_stats = _reconciliation_window(
            prediction_rows,
            existing_settled_ids,
            now=reference_time,
            requested_start=start_date,
            requested_end=end_date,
            max_days=90,
        )
        settled = self.settlements.reconcile_provider(
            sportscore_client, result_start, result_end,
            competition_aliases=competition_aliases,
        )
        reconciliation_errors = list(self.settlements.last_reconciliation_errors)
        settlement_diagnostics = dict(self.settlements.last_reconciliation_stats)
        settlement_diagnostics["result_reconciliation_window"] = result_window_stats
        secondary_settlement_stats: dict[str, Any] = {}
        secondary_provider_errors: list[str] = []
        if iddaa_results_client is not None:
            event_id_links: dict[str, str] = {}
            try:
                event_id_links = IddaaEventLinkStore(
                    self.iddaa_event_links_path
                ).mapping_for(prediction_rows)
                secondary_settlement_stats["event_link_ledger"] = {
                    **dict(iddaa_event_link_stats or {}),
                    "status": "SUCCEEDED",
                    "verified_links_available": len(event_id_links),
                }
            except Exception as exc:
                secondary_settlement_stats["event_link_ledger"] = {
                    "status": "FAILED",
                    "error": f"{type(exc).__name__}: {str(exc)[:180]}",
                    "verified_links_available": 0,
                }
                secondary_provider_errors.append(
                    "iddaa event link ledger: "
                    + secondary_settlement_stats["event_link_ledger"]["error"]
                )
            try:
                # A broken sidecar must not block inline-linked iddaa predictions.
                # The result provider still validates all inline IDs and scores.
                # SportScore may have settled predictions moments ago; refresh the
                # append-only settlement IDs before querying the secondary feed.
                existing_settled_ids = {
                    row.get("prediction_id")
                    for row in self.settlements.list_records()
                    if isinstance(row.get("prediction_id"), str)
                }
                iddaa_results, iddaa_stats = IddaaComResultsProvider(
                    iddaa_results_client,
                    max_dates_per_sport=14,
                    recent_dates_per_sport=7,
                ).fetch_for_predictions(
                    prediction_rows,
                    start_date=result_start,
                    end_date=result_end,
                    now=reference_time,
                    settled_prediction_ids=existing_settled_ids,
                    event_id_links=event_id_links,
                )
                iddaa_settled = self.settlements.reconcile(
                    iddaa_results,
                    settled_at=reference_time,
                    competition_aliases=competition_aliases,
                )
                settled.extend(iddaa_settled)
                iddaa_stats["settled_predictions"] = len(iddaa_settled)
                iddaa_stats["event_ids_from_append_only_ledger"] = (
                    iddaa_stats.get("sidecar_linked_predictions", 0)
                )
                secondary_settlement_stats["iddaa.com"] = iddaa_stats
                secondary_provider_errors.extend(
                    f"iddaa.com sonuç akışı: {item}"
                    for item in iddaa_stats.get("result_request_errors", [])
                )
            except Exception as exc:
                failure = {
                    "status": "FAILED",
                    "error": f"{type(exc).__name__}: {str(exc)[:180]}",
                    "settled_predictions": 0,
                }
                secondary_settlement_stats["iddaa.com"] = failure
                secondary_provider_errors.append(
                    f"iddaa.com sonuç sağlayıcısı: {failure['error']}"
                )
        if secondary_settlement_stats:
            settlement_diagnostics["secondary_providers"] = secondary_settlement_stats
        all_source_errors = [*(source_errors or []), *reconciliation_errors, *recommendation_errors, *secondary_provider_errors]
        performance = self.learning.append_evaluation(only_new_batch=True)
        base_report = build_daily_report(
            engine_version="8.0.0", generated_at=generated_at,
            football_fixtures=football_fixtures,
            basketball_fixtures=basketball_fixtures, eligible=eligible,
            blocked_quality=blocked_quality, analysis_errors=analysis_errors,
            saved_predictions=saved_predictions,
            already_recorded_predictions=already_recorded_predictions,
            simulation_runs=simulation_runs, settlement_count=len(settled),
            performance=performance, data_source_errors=all_source_errors,
            settlement_diagnostics=settlement_diagnostics,
            minimum_data_quality=minimum_data_quality,
            minimum_pick_probability=minimum_pick_probability,
            odds_snapshot_captured_at=odds_snapshot_captured_at,
            odds_source=odds_source,
            odds_parity_verified=odds_parity_verified,
            analysis_error_details=analysis_error_details,
            bet_status_counts=bet_status_counts,
            bet_candidates=bet_candidates,
            include_ai_section=False,
            match_research_summary=match_research_summary,
        )
        try:
            reviews = self.ai.review(
                statistical_report + "\n\n" + base_report,
                instruction,
                minimum_data_quality=minimum_data_quality,
            )
        except Exception:
            # AI is optional commentary. A provider/runtime failure must not
            # discard deterministic analysis or prevent report persistence.
            reviews = {
                "gemini": AIReviewResult(
                    "gemini", "FAILED", error_code="REVIEW_SERVICE_ERROR"
                )
            }
        final_report = build_daily_report(
            engine_version="8.0.0", generated_at=generated_at,
            football_fixtures=football_fixtures,
            basketball_fixtures=basketball_fixtures, eligible=eligible,
            blocked_quality=blocked_quality, analysis_errors=analysis_errors,
            saved_predictions=saved_predictions,
            already_recorded_predictions=already_recorded_predictions,
            simulation_runs=simulation_runs, settlement_count=len(settled),
            performance=performance, ai_reviews=reviews,
            data_source_errors=all_source_errors,
            settlement_diagnostics=settlement_diagnostics,
            minimum_data_quality=minimum_data_quality,
            minimum_pick_probability=minimum_pick_probability,
            odds_snapshot_captured_at=odds_snapshot_captured_at,
            odds_source=odds_source,
            odds_parity_verified=odds_parity_verified,
            analysis_error_details=analysis_error_details,
            bet_status_counts=bet_status_counts,
            bet_candidates=bet_candidates,
            match_research_summary=match_research_summary,
        )
        forecast_preview = _compact_match_result_preview(statistical_report)
        if forecast_preview:
            final_report = final_report.rstrip() + "\n\n" + forecast_preview + "\n"
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        matches_latest = self.reports_dir / "v8_matches_latest.md"
        matches_temporary = matches_latest.with_suffix(".md.tmp")
        matches_report = (
            statistical_report.rstrip()
            + "\n\nPowered by SportScore — https://sportscore.com/\n"
        )
        matches_temporary.write_text(matches_report, encoding="utf-8")
        matches_temporary.replace(matches_latest)
        latest = self.reports_dir / "v8_latest.md"
        temporary = latest.with_suffix(".md.tmp")
        temporary.write_text(final_report, encoding="utf-8")
        temporary.replace(latest)
        try:
            telegram_result = self.telegram.send(final_report)
        except Exception:
            # Reporting is already persisted; notification outages are non-fatal.
            telegram_result = {"status": "FAILED", "error_code": "UNEXPECTED_DELIVERY_ERROR"}
        return {
            "settled_count": len(settled),
            "recommendation_recording": recommendation_recording,
            "settlement_diagnostics": settlement_diagnostics,
            "secondary_settlement_stats": secondary_settlement_stats,
            "source_errors": all_source_errors,
            "reconciliation_errors": reconciliation_errors,
            "performance": performance,
            "ai_reviews": reviews,
            "telegram": telegram_result,
            "report_path": str(latest),
            "matches_report_path": str(matches_latest),
        }
