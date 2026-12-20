"""Coordinates settlement, learning, AI review, report persistence and Telegram delivery."""
from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from ..config import (
    PREDICTIONS_FILE, SETTLEMENTS_FILE, PERFORMANCE_HISTORY_FILE,
    MODEL_STATE_FILE, REPORTS_DIR,
)
from ..learning import LearningEngine
from ..storage.settlements import SettlementStore
from .ai import AIReviewService, GeminiClient, OpenRouterClient
from .reporting import build_daily_report
from .telegram import TelegramClient


class DailyIntegrationPipeline:
    """V8.0 post-analysis workflow; caller supplies the already-built Python report."""

    def __init__(self, *, gemini_key: str | None, openrouter_key: str | None,
                 telegram_token: str | None, telegram_chat_id: str | None,
                 timeout: int = 20, gemini_model: str = "gemini-3.5-flash-lite",
                 openrouter_model: str = "openrouter/free",
                 predictions_path: str | Path = PREDICTIONS_FILE,
                 settlements_path: str | Path = SETTLEMENTS_FILE,
                 performance_path: str | Path = PERFORMANCE_HISTORY_FILE,
                 state_path: str | Path = MODEL_STATE_FILE,
                 reports_dir: str | Path = REPORTS_DIR,
                 ai_service: AIReviewService | None = None,
                 telegram: TelegramClient | None = None):
        self.ai = ai_service or AIReviewService(
            GeminiClient(gemini_key, model=gemini_model, timeout=timeout),
            OpenRouterClient(openrouter_key, model=openrouter_model, timeout=timeout),
        )
        self.telegram = telegram or TelegramClient(
            telegram_token, telegram_chat_id, timeout=timeout
        )
        self.settlements = SettlementStore(predictions_path, settlements_path)
        self.learning = LearningEngine(
            predictions_path, settlements_path, performance_path, state_path
        )
        self.reports_dir = Path(reports_dir)

    def run(self, *, statistical_report: str, sportscore_client: Any,
            start_date: date | str, end_date: date | str,
            generated_at: str, football_fixtures: int, basketball_fixtures: int,
            eligible: int, blocked_quality: int, analysis_errors: int,
            saved_predictions: int, already_recorded_predictions: int = 0,
            simulation_runs: dict[str, int] | None = None, instruction: str = "",
            source_errors: list[str] | None = None,
            minimum_data_quality: int = 75,
            analysis_error_details: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        if not isinstance(statistical_report, str) or not statistical_report.strip():
            raise ValueError("Python istatistik raporu boş olamaz.")
        settled = self.settlements.reconcile_provider(
            sportscore_client, start_date, end_date
        )
        reconciliation_errors = list(self.settlements.last_reconciliation_errors)
        settlement_diagnostics = dict(self.settlements.last_reconciliation_stats)
        all_source_errors = [*(source_errors or []), *reconciliation_errors]
        performance = self.learning.append_evaluation()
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
            analysis_error_details=analysis_error_details,
            include_ai_section=False,
        )
        reviews = self.ai.review(
            statistical_report + "\n\n" + base_report,
            instruction,
            minimum_data_quality=minimum_data_quality,
        )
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
            analysis_error_details=analysis_error_details,
        )
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        latest = self.reports_dir / "v8_latest.md"
        temporary = latest.with_suffix(".md.tmp")
        temporary.write_text(final_report, encoding="utf-8")
        temporary.replace(latest)
        telegram_result = self.telegram.send(final_report)
        return {
            "settled_count": len(settled),
            "settlement_diagnostics": settlement_diagnostics,
            "source_errors": all_source_errors,
            "reconciliation_errors": reconciliation_errors,
            "performance": performance,
            "ai_reviews": reviews,
            "telegram": telegram_result,
            "report_path": str(latest),
        }
