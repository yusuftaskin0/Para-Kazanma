"""V8 integration tests: Gemini-only commentary, deterministic reporting and Telegram."""
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock, patch

import requests

from scripts.engine.integrations.ai import (
    AIReviewResult,
    AIReviewService,
    GeminiClient,
)
from scripts.engine.integrations.pipeline import (
    DailyIntegrationPipeline,
    _reconciliation_window,
)
from scripts.engine.integrations.reporting import build_daily_report
from scripts.engine.integrations.telegram import TelegramClient, split_message


class IntegrationTests(unittest.TestCase):
    @staticmethod
    def response(data, status=200):
        response = Mock()
        response.status_code = status
        response.json.return_value = data
        response.raise_for_status.return_value = None
        return response

    def test_gemini_parses_text(self):
        session = Mock()
        session.post.return_value = self.response({
            "candidates": [{"content": {"parts": [{"text": "review"}]}}]
        })
        result = GeminiClient("secret", session=session).review("report")
        self.assertEqual(result.status, "SUCCEEDED")
        self.assertEqual(result.text, "review")

    def test_gemini_missing_key_is_skipped(self):
        result = GeminiClient(None).review("report")
        self.assertEqual(result.status, "SKIPPED")
        self.assertEqual(result.error_code, "MISSING_API_KEY")

    def test_gemini_empty_response_is_failure(self):
        session = Mock()
        session.post.return_value = self.response({"candidates": []})
        result = GeminiClient("secret", session=session).review("report")
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(result.error_code, "EMPTY_RESPONSE")

    def test_gemini_http_error_is_reported_without_raising(self):
        session = Mock()
        response = self.response({}, status=503)
        response.raise_for_status.side_effect = requests.HTTPError(response=response)
        session.post.return_value = response
        result = GeminiClient("secret", max_retries=0, session=session).review("report")
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(result.error_code, "HTTP_503")

    def test_gemini_retries_transient_503_then_succeeds(self):
        session = Mock()
        busy = self.response({}, status=503)
        busy.raise_for_status.side_effect = requests.HTTPError(response=busy)
        success = self.response({
            "candidates": [{"content": {"parts": [{"text": "review after retry"}]}}]
        })
        session.post.side_effect = [busy, success]
        from unittest.mock import patch
        with patch("scripts.engine.integrations.ai.time.sleep"):
            result = GeminiClient("secret", max_retries=2, session=session).review("report")
        self.assertEqual(result.status, "SUCCEEDED")
        self.assertEqual(result.text, "review after retry")
        self.assertEqual(session.post.call_count, 2)

    def test_gemini_timeout_is_reported_without_raising(self):
        session = Mock()
        session.post.side_effect = requests.Timeout()
        result = GeminiClient("secret", session=session).review("report")
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(result.error_code, "TIMEOUT")

    def test_ai_service_runs_only_gemini(self):
        gemini = Mock()
        gemini.review.return_value = AIReviewResult(
            "gemini", "SUCCEEDED", "Gemini reviewed the report."
        )
        result = AIReviewService(gemini).review("report", minimum_data_quality=80)
        self.assertEqual(set(result), {"gemini"})
        self.assertEqual(result["gemini"].status, "SUCCEEDED")
        gemini.review.assert_called_once()

    def test_ai_service_accepts_production_quality_threshold_75(self):
        gemini = Mock()
        gemini.review.return_value = AIReviewResult(
            "gemini", "SUCCEEDED", "The report was reviewed."
        )
        result = AIReviewService(gemini).review("report", minimum_data_quality=75)
        self.assertEqual(result["gemini"].status, "SUCCEEDED")
        self.assertIn("75/100", gemini.review.call_args.args[1])

    def test_ai_service_rejects_quality_threshold_below_production_floor(self):
        gemini = Mock()
        with self.assertRaises(ValueError):
            AIReviewService(gemini).review("report", minimum_data_quality=74)
        gemini.review.assert_not_called()

    def test_ai_service_rejects_invalid_quality_threshold_values(self):
        gemini = Mock()
        for threshold in (True, 101, 74):
            with self.subTest(threshold=threshold):
                with self.assertRaises(ValueError):
                    AIReviewService(gemini).review(
                        "report", minimum_data_quality=threshold
                    )
        gemini.review.assert_not_called()

    def test_ai_service_keeps_gemini_failure_status(self):
        gemini = Mock()
        gemini.review.return_value = AIReviewResult(
            "gemini", "FAILED", error_code="TIMEOUT"
        )
        result = AIReviewService(gemini).review("report")
        self.assertEqual(result["gemini"].status, "FAILED")
        self.assertEqual(result["gemini"].error_code, "TIMEOUT")

    def test_ai_output_rejects_not_run_claim(self):
        result = AIReviewService._validate_generated_status(
            AIReviewResult("gemini", "SUCCEEDED", "The analysis was NOT_RUN."),
            80,
        )
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(result.error_code, "OUTPUT_STATUS_CONTRADICTION")

    def test_ai_output_rejects_stale_quality_threshold(self):
        result = AIReviewService._validate_generated_status(
            AIReviewResult(
                "gemini", "SUCCEEDED",
                "The minimum data quality threshold is 75/100."
            ),
            80,
        )
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(
            result.error_code, "OUTPUT_QUALITY_THRESHOLD_CONTRADICTION"
        )

    def test_ai_output_rejects_explicit_turkish_quality_threshold(self):
        result = AIReviewService._validate_generated_status(
            AIReviewResult(
                "gemini", "SUCCEEDED",
                "Minimum veri kalitesi eşiği: 75/100."
            ),
            80,
        )
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(
            result.error_code, "OUTPUT_QUALITY_THRESHOLD_CONTRADICTION"
        )

    def test_ai_output_ignores_unrelated_percentages_near_quality_word(self):
        result = AIReviewService._validate_generated_status(
            AIReviewResult(
                "gemini", "SUCCEEDED",
                "Data quality looks strong. The most likely outcome has 80% probability."
            ),
            80,
        )
        self.assertEqual(result.status, "SUCCEEDED")

    def test_ai_output_rejects_explicit_minimum_quality_score(self):
        result = AIReviewService._validate_generated_status(
            AIReviewResult(
                "gemini", "SUCCEEDED",
                "Minimum quality score: 75/100."
            ),
            80,
        )
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(
            result.error_code, "OUTPUT_QUALITY_THRESHOLD_CONTRADICTION"
        )

    def test_ai_output_accepts_configured_quality_threshold(self):
        result = AIReviewService._validate_generated_status(
            AIReviewResult(
                "gemini", "SUCCEEDED",
                "The configured data quality threshold is 80/100."
            ),
            80,
        )
        self.assertEqual(result.status, "SUCCEEDED")

    def test_telegram_splits_long_messages(self):
        chunks = split_message("x" * 850, 300)
        self.assertEqual([len(item) for item in chunks], [300, 300, 250])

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

    def test_report_separates_new_from_cumulative_settlements(self):
        report = build_daily_report(
            engine_version="8.0", generated_at="now",
            football_fixtures=1, basketball_fixtures=0, eligible=1,
            blocked_quality=0, analysis_errors=0, saved_predictions=1,
            settlement_count=2,
            performance={
                "settled_prediction_count": 7,
                "market_observation_count": 24,
                "overall": {"accuracy": 0.7},
            },
        )
        self.assertIn("Bu çalıştırmada yeni sonuçlandırılan tahmin: 2", report)
        self.assertIn("Toplam sonuçlandırılmış tahmin: 7", report)
        self.assertIn(
            "0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7", report
        )

    def test_report_distinguishes_feed_and_detail_result_counts(self):
        report = build_daily_report(
            engine_version="8.0", generated_at="now",
            football_fixtures=1, basketball_fixtures=0, eligible=1,
            blocked_quality=0, analysis_errors=0, saved_predictions=1,
            settlement_diagnostics={
                "window_start": "2026-12-19",
                "window_end": "2026-12-20",
                "accepted_finished_feed_results": 8,
                "accepted_finished_detail_results": 2,
                "accepted_finished_results": 10,
                "duplicate_finished_result_event_records": 1,
                "settlement_validation_errors": 0,
                "settled_predictions": 2,
                "by_sport": {"football": {
                    "feed_status": "OK",
                    "accepted_finished_feed_results": 8,
                    "accepted_finished_detail_results": 2,
                    "accepted_finished_results": 10,
                    "duplicate_finished_result_event_records": 1,
                    "settlement_validation_errors": 0,
                }},
            },
        )
        self.assertIn("Sonuç akışından kabul edilen tamamlanmış kayıt: 8", report)
        self.assertIn("Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 2", report)
        self.assertIn("Toplam kabul edilen tamamlanmış kayıt: 10", report)

    def test_report_includes_per_fixture_analysis_errors(self):
        report = build_daily_report(
            engine_version="8.0", generated_at="now",
            football_fixtures=1, basketball_fixtures=0, eligible=0,
            blocked_quality=1, analysis_errors=1, saved_predictions=0,
            analysis_error_details=[{
                "sport": "football",
                "fixture": "Home - Away",
                "reason": "DataSourceError: history timeout",
            }],
        )
        self.assertIn("Analiz hatası ayrıntıları", report)
        self.assertIn(
            "football | Home - Away: DataSourceError: history timeout", report
        )

    def test_report_shows_only_gemini_provider(self):
        report = build_daily_report(
            engine_version="8.0", generated_at="now",
            football_fixtures=0, basketball_fixtures=0, eligible=0,
            blocked_quality=0, analysis_errors=0, saved_predictions=0,
            ai_reviews={
                "gemini": AIReviewResult(
                    "gemini", "SKIPPED", error_code="MISSING_API_KEY"
                )
            },
        )
        self.assertIn("Gemini", report)
        self.assertNotIn("OpenRouter", report)

    def test_pipeline_caps_optional_gemini_review_to_one_short_attempt(self):
        pipeline = DailyIntegrationPipeline(
            gemini_key="test-key",
            telegram_token=None,
            telegram_chat_id=None,
            timeout=20,
        )
        self.assertEqual(pipeline.ai.gemini.timeout, 8)
        self.assertEqual(pipeline.ai.gemini.max_retries, 0)
        self.assertEqual(pipeline.telegram.timeout, 10)
        self.assertEqual(pipeline.telegram.max_attempts, 2)

    def test_pipeline_saves_report_when_ai_provider_raises(self):
        class RaisingAI:
            def review(self, *args, **kwargs):
                raise RuntimeError("simulated Gemini outage")

        class EmptySportScore:
            def get_fixtures_range(self, **kwargs):
                return []

        class NoopTelegram:
            def __init__(self):
                self.message = None

            def send(self, message):
                self.message = message
                return {"status": "SUCCEEDED"}

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            telegram = NoopTelegram()
            pipeline = DailyIntegrationPipeline(
                gemini_key=None,
                telegram_token=None,
                telegram_chat_id=None,
                ai_service=RaisingAI(),
                telegram=telegram,
                predictions_path=root / "predictions.jsonl",
                settlements_path=root / "settlements.jsonl",
                performance_path=root / "performance.jsonl",
                state_path=root / "model-state.json",
                iddaa_event_links_path=root / "iddaa_event_links.jsonl",
                reports_dir=root / "reports",
            )
            statistical_report = (
                "Python deterministic facts.\n\n"
                "## MAÇ SONUCU TAHMİNLERİ (1X2 — bahis önerisi değildir)\n"
                "- Veri kalitesi ve 1X2 tahmini bulunan maç: 12\n"
                "- Model olasılığı en az 70% olan sonuç: 3\n"
                "- Model + MC + stres + bootstrap %95 alt sınır kapısını geçen sonuç: 1\n"
                "- BASKETBOL | Home FC - Away FC: **Home FC kazanır** | model=82.0% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI\n"
                "## FUTBOL\n"
            )
            result = pipeline.run(
                statistical_report=statistical_report,
                sportscore_client=EmptySportScore(),
                start_date="2026-01-01", end_date="2026-01-01",
                generated_at="now", football_fixtures=0, basketball_fixtures=0,
                eligible=0, blocked_quality=0, analysis_errors=0,
                saved_predictions=0, minimum_data_quality=80,
            )
            saved_report = (root / "reports" / "v8_latest.md").read_text(
                encoding="utf-8"
            )
            match_report = (root / "reports" / "v8_matches_latest.md").read_text(encoding="utf-8")
        self.assertTrue(result["report_path"].endswith("v8_latest.md"))
        self.assertIn("Gemini", saved_report)
        self.assertIn("REVIEW_SERVICE_ERROR", saved_report)
        self.assertIn("MAÇ SONUCU TAHMİNLERİ", saved_report)
        self.assertIn("Home FC kazanır", saved_report)
        self.assertIn("Home FC kazanır", telegram.message)
        self.assertIn("Tam maç listesi", saved_report)
        self.assertIn("Python deterministic facts.", match_report)
        self.assertIn("Powered by SportScore", match_report)
        self.assertIn("https://sportscore.com/", match_report)
        self.assertTrue(result["matches_report_path"].endswith("v8_matches_latest.md"))



def test_report_exposes_actual_settlement_lookup_batch_progress():
    report = build_daily_report(
        engine_version="8.0", generated_at="now",
        football_fixtures=0, basketball_fixtures=0, eligible=0,
        blocked_quality=0, analysis_errors=0, saved_predictions=0,
        settlement_diagnostics={
            "by_sport": {"football": {
                "detail_lookup_budget": 40,
                "detail_lookup_candidate_count": 20,
                "detail_lookup_rows_attempted": 18,
                "detail_lookup_deferred_predictions": 50,
            }}
        },
    )
    assert "Çalıştırma başına ayrıntı API sorgu bütçesi: 40" in report
    assert "Bu tur için seçilen ayrıntı sorgu adayı: 20" in report
    assert "Ayrıntı sorgusu denenen farklı maç: 18" in report
    assert "Sonraki uzlaştırma turuna bırakılan tahmin: 50" in report


def test_report_exposes_matched_but_unsettled_predictions():
    report = build_daily_report(
        engine_version="8.0", generated_at="now",
        football_fixtures=1, basketball_fixtures=0, eligible=1,
        blocked_quality=0, analysis_errors=0, saved_predictions=0,
        settlement_diagnostics={
            "matched_but_not_settled": 2,
            "unsettled_past_predictions": 3,
            "by_sport": {
                "football": {
                    "matched_but_not_settled": 2,
                    "unsettled_past_predictions": 3,
                    "settled_predictions": 1,
                }
            },
        },
    )
    assert "Eşleştiği hâlde sonuçlandırılamayan tahmin: 2" in report
    assert "Henüz sonuçlandırılmamış geçmiş tahmin: 3" in report



def test_summary_report_discloses_probability_gate_and_odds_snapshot():
    report = build_daily_report(
        engine_version="8.0", generated_at="now",
        football_fixtures=0, basketball_fixtures=0, eligible=0,
        blocked_quality=0, analysis_errors=0, saved_predictions=0,
        minimum_pick_probability=0.70,
        odds_snapshot_captured_at="2026-12-20T18:00:00+00:00",
        odds_source="dino.markets:iddaa_tr",
        odds_parity_verified=False,
    )
    assert "Minimum model olasılığı eşiği: 70%" in report
    assert "Oran snapshot zamanı: 2026-12-20T18:00:00+00:00" in report
    assert "Oran verisi kaynağı: dino.markets:iddaa_tr" in report
    assert "iddaa.com fiyat paritesi: DOĞRULANMADI — EV/value kapalı" in report
    assert "iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz." in report
    assert "v8_matches_latest.md" in report

def test_summary_report_limits_iddaa_parity_claim_to_exact_mbs_one_matches():
    report = build_daily_report(
        engine_version="8.0", generated_at="now",
        football_fixtures=0, basketball_fixtures=0, eligible=0,
        blocked_quality=0, analysis_errors=0, saved_predictions=0,
        odds_parity_verified=True,
    )
    assert (
        "iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için"
        in report
    )


def test_summary_report_exposes_deferred_provider_detail_queue():
    report = build_daily_report(
        engine_version="8.0", generated_at="now",
        football_fixtures=0, basketball_fixtures=0, eligible=0,
        blocked_quality=0, analysis_errors=0, saved_predictions=0,
        settlement_diagnostics={
            "by_sport": {"football": {
                "detail_lookup_queue_exhausted": True,
                "detail_lookup_skipped_non_sportscore_predictions": 2,
            }}
        },
        include_ai_section=False,
    )
    assert "İstek kuyruğu dolduğu için detay araması durduruldu: True" in report
    assert "SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 2" in report


def test_summary_report_includes_required_sportscore_attribution():
    report = build_daily_report(
        engine_version="8.0", generated_at="now",
        football_fixtures=0, basketball_fixtures=0, eligible=0,
        blocked_quality=0, analysis_errors=0, saved_predictions=0,
        include_ai_section=False,
    )
    assert "Powered by SportScore" in report
    assert "https://sportscore.com/" in report


def test_summary_report_explains_correlated_market_observations():
    report = build_daily_report(
        engine_version="8.0", generated_at="now",
        football_fixtures=0, basketball_fixtures=0, eligible=0,
        blocked_quality=0, analysis_errors=0, saved_predictions=0,
        performance={
            "settled_prediction_count": 2,
            "market_observation_count": 10,
            "overall": {"brier": 0.2, "log_loss": 0.5, "accuracy": 0.7},
            "early_warning": {"ready": False},
        },
    )
    assert "pazar gözlemi sayısı bağımsız maç sayısı değildir" in report


    def test_pipeline_runs_secondary_iddaa_provider_and_reports_provider_diagnostics(self):
        class EmptySportScore:
            def get_fixtures_range(self, **kwargs):
                return []

        class NoopAI:
            def review(self, *args, **kwargs):
                return {
                    "gemini": AIReviewResult(
                        "gemini", "SKIPPED", error_code="MISSING_API_KEY"
                    )
                }

        class NoopTelegram:
            def send(self, message):
                return {"status": "SUCCEEDED"}

        provider_stats = {
            "status": "NO_VERIFIED_FINISHED_RESULTS",
            "eligible_linked_predictions": 2,
            "unlinked_pending_predictions": 1,
            "result_requests": 2,
            "result_request_errors": [],
            "provider_raw_records": 1,
            "accepted_finished_results": 0,
            "not_finished_events": 1,
            "invalid_score_events": 0,
            "ambiguous_event_ids": 0,
            "settled_predictions": 0,
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pipeline = DailyIntegrationPipeline(
                gemini_key=None,
                telegram_token=None,
                telegram_chat_id=None,
                ai_service=NoopAI(),
                telegram=NoopTelegram(),
                predictions_path=root / "predictions.jsonl",
                settlements_path=root / "settlements.jsonl",
                performance_path=root / "performance.jsonl",
                state_path=root / "model-state.json",
                reports_dir=root / "reports",
            )
            with patch(
                "scripts.engine.integrations.pipeline.IddaaComResultsProvider"
            ) as provider_class:
                provider_class.return_value.fetch_for_predictions.return_value = (
                    [], provider_stats
                )
                result = pipeline.run(
                    statistical_report="Deterministic report.",
                    sportscore_client=EmptySportScore(),
                    iddaa_results_client=object(),
                    start_date="2026-12-22",
                    end_date="2026-12-23",
                    generated_at="2026-12-23T20:00:00+00:00",
                    football_fixtures=0,
                    basketball_fixtures=0,
                    eligible=0,
                    blocked_quality=0,
                    analysis_errors=0,
                    saved_predictions=0,
                    iddaa_event_link_stats={
                        "predictions_checked": 3268,
                        "exact_links_appended": 59,
                        "already_linked": 0,
                        "conflicts_quarantined": 0,
                    },
                )
            report = (root / "reports" / "v8_latest.md").read_text(
                encoding="utf-8"
            )

        provider_class.assert_called_once()
        provider_class.return_value.fetch_for_predictions.assert_called_once()
        self.assertEqual(
            result["secondary_settlement_stats"]["iddaa.com"]["result_requests"],
            2,
        )
        ledger = result["secondary_settlement_stats"]["event_link_ledger"]
        self.assertEqual(ledger["status"], "SUCCEEDED")
        self.assertEqual(ledger["verified_links_available"], 0)
        self.assertNotIn("error", ledger)
        self.assertEqual(ledger["exact_links_appended"], 59)
        self.assertEqual(
            result["secondary_settlement_stats"]["event_link_ledger"]["predictions_checked"],
            3268,
        )
        self.assertIn("İkincil sonuç kaynağı: iddaa.com", report)
        self.assertIn("Bağlantılı bekleyen tahmin: 2", report)
        self.assertIn("Tamamlanmamış olay: 1", report)



class ReconciliationWindowTests(unittest.TestCase):
    def test_backfill_window_reaches_old_pending_predictions_but_caps_at_90_days(self):
        now = datetime(2026, 12, 23, 20, 0, tzinfo=timezone.utc)
        predictions = [
            {"prediction_id": "recent", "sport": "football", "kickoff": (now - timedelta(days=12)).isoformat()},
            {"prediction_id": "older", "sport": "basketball", "kickoff": (now - timedelta(days=60)).isoformat()},
            {"prediction_id": "too_old", "sport": "football", "kickoff": (now - timedelta(days=120)).isoformat()},
            {"prediction_id": "already_settled", "sport": "football", "kickoff": (now - timedelta(days=80)).isoformat()},
            {"prediction_id": "future", "sport": "football", "kickoff": (now + timedelta(days=1)).isoformat()},
        ]

        start, end, stats = _reconciliation_window(
            predictions,
            {"already_settled"},
            now=now,
            requested_start=(now.date() - timedelta(days=7)).isoformat(),
            requested_end=now.date().isoformat(),
            max_days=90,
        )

        self.assertEqual(end, now.date().isoformat())
        self.assertEqual(start, (now.date() - timedelta(days=89)).isoformat())
        self.assertEqual(stats["pending_past_kickoff_predictions"], 3)
        self.assertEqual(stats["earliest_pending_kickoff_date"], (now.date() - timedelta(days=120)).isoformat())
        self.assertEqual(stats["pending_older_than_window"], 1)
        self.assertEqual(stats["window_days"], 90)

    def test_backfill_window_preserves_requested_start_when_no_past_pending(self):
        now = datetime(2026, 12, 23, 20, 0, tzinfo=timezone.utc)
        start, end, stats = _reconciliation_window(
            [],
            set(),
            now=now,
            requested_start="2026-12-20",
            requested_end="2026-12-23",
        )
        self.assertEqual(start, "2026-12-20")
        self.assertEqual(end, "2026-12-23")
        self.assertEqual(stats["pending_past_kickoff_predictions"], 0)

if __name__ == "__main__":
    unittest.main()


class TelegramCliDiagnosticsTests(unittest.TestCase):
    def test_run_v8_prints_telegram_error_code_without_sensitive_fields(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        import scripts.run_v8 as run_v8

        telegram = SimpleNamespace(
            status="FAILED",
            error_code="HTTP_403",
            sent_parts=0,
            total_parts=16,
        )
        result = {
            "status": "SUCCEEDED",
            "fixtures": {"football": 10, "basketball": 5},
            "blocked_quality": 0,
            "analysis_errors": 0,
            "saved_predictions": 4,
            "integration": {"telegram": telegram},
        }

        class FakeRunner:
            def run(self):
                return result

        output = []
        with patch.object(run_v8, "V8DailyRunner", FakeRunner):
            with patch("builtins.print", side_effect=lambda *args, **kwargs: output.append(" ".join(map(str, args)))):
                self.assertEqual(run_v8.main(), 0)

        line = next(item for item in output if item.startswith("Telegram:"))
        self.assertEqual(line, "Telegram: FAILED (HTTP_403; parça=0/16)")
        self.assertNotIn("token", line.casefold())
        self.assertNotIn("chat_id", line.casefold())
