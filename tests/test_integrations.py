"""Unit tests for external integration adapters using mocked HTTP sessions."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from scripts.engine.integrations.ai import (
    GeminiClient, OpenRouterClient, AIReviewService, AIReviewResult,
)
from scripts.engine.integrations.pipeline import DailyIntegrationPipeline
from scripts.engine.integrations.telegram import TelegramClient, split_message
from scripts.engine.integrations.reporting import build_daily_report


class IntegrationTests(unittest.TestCase):
    def response(self, data, status=200):
        response = Mock()
        response.status_code = status
        response.json.return_value = data
        response.raise_for_status.return_value = None
        return response

    def test_openrouter_sets_bearer_auth_header(self):
        session = Mock()
        session.post.return_value = self.response({"choices": [{"message": {"content": "review"}}]})
        result = OpenRouterClient("secret", session=session).review("report")
        self.assertEqual(result.status, "SUCCEEDED")
        self.assertEqual(session.post.call_args.kwargs["headers"]["Authorization"], "Bearer secret")

    def test_openrouter_missing_key_is_skipped(self):
        result = OpenRouterClient(None).review("report")
        self.assertEqual(result.status, "SKIPPED")

    def test_gemini_parses_text(self):
        session = Mock()
        session.post.return_value = self.response({"candidates": [{"content": {"parts": [{"text": "review"}]}}]})
        result = GeminiClient("secret", session=session).review("report")
        self.assertEqual(result.text, "review")

    def test_ai_service_runs_secondary_even_if_primary_skipped(self):
        gemini = Mock()
        gemini.review.return_value = type("R", (), {"status": "SKIPPED", "text": None})()
        router = Mock()
        router.review.return_value = type("R", (), {"status": "SUCCEEDED", "text": "ok"})()
        result = AIReviewService(gemini, router).review("report")
        self.assertEqual(result["openrouter"].status, "SUCCEEDED")
        router.review.assert_called_once()

    def test_telegram_splits_long_messages(self):
        chunks = split_message("x" * 850, 300)
        self.assertEqual([len(x) for x in chunks], [300, 300, 250])

    def test_telegram_requires_api_ok(self):
        session = Mock()
        session.post.return_value = self.response({"ok": False})
        result = TelegramClient("token", "chat", session=session).send("hello")
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(result.error_code, "API_REJECTED")

    def test_telegram_success(self):
        session = Mock()
        session.post.return_value = self.response({"ok": True})
        result = TelegramClient("token", "chat", session=session).send("hello")
        self.assertEqual(result.status, "SUCCEEDED")
        self.assertEqual(result.sent_parts, 1)

    def test_report_surfaces_partial_data_source_failures(self):
        report = build_daily_report(
            engine_version="8.0", generated_at="now",
            football_fixtures=1, basketball_fixtures=0, eligible=1,
            blocked_quality=0, analysis_errors=0, saved_predictions=1,
            data_source_errors=["basketball: SportScore result feed unavailable"],
        )
        self.assertIn("Veri kaynağı / sonuç doğrulama uyarıları", report)
        self.assertIn("basketball: SportScore result feed unavailable", report)

    def test_report_separates_duplicate_predictions_and_actual_simulation_runs(self):
        report = build_daily_report(
            engine_version="8.0", generated_at="now", football_fixtures=3,
            basketball_fixtures=0, eligible=2, blocked_quality=0,
            analysis_errors=1, saved_predictions=1,
            already_recorded_predictions=1,
            simulation_runs={"monte_carlo": 100, "stress_test": 50, "bootstrap": 25},
        )
        self.assertIn("Yeni kaydedilen pre-match tahmin: 1", report)
        self.assertIn("Zaten kayıtlı olduğu için atlanan: 1", report)
        self.assertIn("Monte Carlo=100", report)
        self.assertIn("Stres testi=50", report)
        self.assertIn("Bootstrap=25", report)

    def test_report_can_omit_ai_placeholders_from_review_context(self):
        report = build_daily_report(
            engine_version="8.0", generated_at="now",
            football_fixtures=1, basketball_fixtures=1, eligible=1,
            blocked_quality=0, analysis_errors=0, saved_predictions=1,
            minimum_data_quality=75, include_ai_section=False,
        )
        self.assertIn("Minimum veri kalitesi eşiği: 75/100", report)
        self.assertNotIn("AI yorumları", report)
        self.assertNotIn("NOT_RUN", report)

    def test_report_includes_per_fixture_analysis_error_diagnostics(self):
        report = build_daily_report(
            engine_version="8.0", generated_at="now",
            football_fixtures=1, basketball_fixtures=0, eligible=0,
            blocked_quality=1, analysis_errors=1, saved_predictions=0,
            analysis_error_details=[{
                "sport": "football", "fixture": "Home - Away",
                "reason": "DataSourceError: history timeout",
            }],
        )
        self.assertIn("Analiz hatası ayrıntıları", report)
        self.assertIn("football | Home - Away: DataSourceError: history timeout", report)

    def test_report_renders_provider_detail_lookup_diagnostics(self):
        report = build_daily_report(
            engine_version="8.0", generated_at="now",
            football_fixtures=1, basketball_fixtures=0, eligible=1,
            blocked_quality=0, analysis_errors=0, saved_predictions=1,
            settlement_diagnostics={
                "window_start": "2026-12-19", "window_end": "2026-12-20",
                "pending_past_kickoff_predictions": 1, "provider_raw_records": 10,
                "accepted_finished_results": 10, "matched_prediction_fixtures": 0,
                "unmatched_finished_results": 10, "past_predictions_without_result": 1,
                "by_sport": {
                    "football": {
                        "feed_status": "OK", "detail_lookup_attempted": 1,
                        "detail_lookup_matched": 0, "detail_lookup_failed": 1,
                        "detail_lookup_samples": [{
                            "outcome": "request_failed", "error": "HTTPError: 404",
                        }],
                    }
                },
            },
        )
        self.assertIn("Detay araması denemesi: 1", report)
        self.assertIn("Detay isteği hatası: 1", report)
        self.assertIn("request_failed", report)
        self.assertIn("HTTPError: 404", report)

    def test_ai_review_rejects_generated_not_run_status_echo(self):
        gemini = Mock()
        gemini.review.return_value = AIReviewResult(
            "gemini", "SUCCEEDED", "Both providers returned NOT_RUN."
        )
        router = Mock()
        router.review.return_value = AIReviewResult(
            "openrouter", "SUCCEEDED", "Both providers were not run."
        )
        result = AIReviewService(gemini, router).review("report", minimum_data_quality=75)
        self.assertEqual(result["gemini"].status, "FAILED")
        self.assertEqual(result["gemini"].error_code, "OUTPUT_STATUS_CONTRADICTION")
        self.assertEqual(result["openrouter"].status, "FAILED")
        self.assertEqual(result["openrouter"].error_code, "OUTPUT_STATUS_CONTRADICTION")

    def test_ai_review_rejects_stale_quality_threshold(self):
        gemini = Mock()
        gemini.review.return_value = AIReviewResult(
            "gemini", "SUCCEEDED", "The minimum data quality threshold is 80/100."
        )
        router = Mock()
        router.review.return_value = AIReviewResult(
            "openrouter", "SUCCEEDED", "The configured threshold is 75/100."
        )
        result = AIReviewService(gemini, router).review("report", minimum_data_quality=75)
        self.assertEqual(result["gemini"].status, "FAILED")
        self.assertEqual(result["gemini"].error_code, "OUTPUT_QUALITY_THRESHOLD_CONTRADICTION")
        self.assertEqual(result["openrouter"].status, "SUCCEEDED")

    def test_ai_review_rejects_stale_quality_percentage_in_narrative(self):
        gemini = Mock()
        gemini.review.return_value = AIReviewResult(
            "gemini", "SUCCEEDED",
            "Three fixtures were blocked due to low data quality (<80/100).",
        )
        router = Mock()
        router.review.return_value = AIReviewResult(
            "openrouter", "SUCCEEDED", "The configured data quality is 75/100."
        )
        result = AIReviewService(gemini, router).review("report", minimum_data_quality=75)
        self.assertEqual(result["gemini"].status, "FAILED")
        self.assertEqual(result["gemini"].error_code, "OUTPUT_QUALITY_THRESHOLD_CONTRADICTION")
        self.assertEqual(result["openrouter"].status, "SUCCEEDED")

    def test_pipeline_never_sends_ai_placeholders_to_reviewers(self):
        captured = {}

        class CaptureAI:
            def review(self, report, instruction="", minimum_data_quality=75):
                captured["report"] = report
                captured["minimum_data_quality"] = minimum_data_quality
                return {
                    "gemini": AIReviewResult("gemini", "SUCCEEDED", "Gemini reviewed the report."),
                    "openrouter": AIReviewResult("openrouter", "SUCCEEDED", "OpenRouter reviewed the report."),
                }

        class EmptySportScore:
            def get_fixtures_range(self, **kwargs):
                return []

        class NoopTelegram:
            def send(self, message):
                return None

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pipeline = DailyIntegrationPipeline(
                gemini_key=None, openrouter_key=None, telegram_token=None,
                telegram_chat_id=None, ai_service=CaptureAI(), telegram=NoopTelegram(),
                predictions_path=root / "predictions.jsonl",
                settlements_path=root / "settlements.jsonl",
                performance_path=root / "performance.jsonl",
                state_path=root / "model-state.json",
                reports_dir=root / "reports",
            )
            pipeline.run(
                statistical_report="Python deterministic facts.",
                sportscore_client=EmptySportScore(),
                start_date="2026-01-01", end_date="2026-01-01",
                generated_at="now", football_fixtures=0, basketball_fixtures=0,
                eligible=0, blocked_quality=0, analysis_errors=0, saved_predictions=0,
                minimum_data_quality=75,
            )
        self.assertNotIn("NOT_RUN", captured["report"])
        self.assertNotIn("AI yorumları", captured["report"])
        self.assertIn("Minimum veri kalitesi eşiği: 75/100", captured["report"])
        self.assertEqual(captured["minimum_data_quality"], 75)

    def test_report_distinguishes_ai_commentary(self):
        report = build_daily_report(engine_version="8.0", generated_at="now",
            football_fixtures=1, basketball_fixtures=2, eligible=1,
            blocked_quality=1, analysis_errors=0, saved_predictions=1)
        self.assertIn("AI yorumları", report)
        self.assertIn("NOT_RUN", report)


if __name__ == "__main__":
    unittest.main()
