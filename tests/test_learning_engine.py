"""Tests for learning metrics and guarded parameter promotion/rollback."""
from pathlib import Path
import json
import tempfile
import unittest

from scripts.engine.errors import DataValidationError
from scripts.engine.learning.metrics import calculate_metrics, calculate_winner_metrics, grouped_metrics
from scripts.engine.learning.engine import LearningEngine
from scripts.engine.integrations.reporting import build_daily_report


class LearningMetricsTests(unittest.TestCase):
    def test_perfect_predictions_have_zero_proper_scores(self):
        metrics = calculate_metrics([
            {"probability": 1.0, "outcome": 1},
            {"probability": 0.0, "outcome": 0},
        ])
        self.assertEqual(metrics["brier"], 0.0)
        self.assertAlmostEqual(metrics["log_loss"], 0.0)
        self.assertEqual(metrics["accuracy"], 1.0)

    def test_invalid_probability_rejected(self):
        with self.assertRaises(DataValidationError):
            calculate_metrics([{"probability": 1.2, "outcome": 1}])

    def test_grouped_by_sport_league_market_and_model_version(self):
        rows = [
            {"sport": "football", "competition": "League A", "market": "home_win",
             "model_version": "model-v1", "probability": .7, "outcome": 1},
            {"sport": "football", "competition": "League A", "market": "home_win",
             "model_version": "model-v2", "probability": .8, "outcome": 1},
            {"sport": "football", "competition": "League A", "market": "home_win",
             "model_version": "model-v2", "probability": .6, "outcome": 0},
        ]
        grouped = grouped_metrics(rows)
        self.assertEqual(set(grouped), {
            "football|League A|home_win|model-v1",
            "football|League A|home_win|model-v2",
        })
        self.assertEqual(grouped["football|League A|home_win|model-v1"]["count"], 1)
        self.assertEqual(grouped["football|League A|home_win|model-v2"]["count"], 2)
        self.assertAlmostEqual(grouped["football|League A|home_win|model-v2"]["brier"], .20)

    def test_winner_metrics_count_one_complete_distribution_per_fixture(self):
        rows = [
            {"prediction_id": "f1", "sport": "football", "market": "home_win", "probability": .60, "outcome": True},
            {"prediction_id": "f1", "sport": "football", "market": "draw", "probability": .25, "outcome": False},
            {"prediction_id": "f1", "sport": "football", "market": "away_win", "probability": .15, "outcome": False},
            {"prediction_id": "f2", "sport": "football", "market": "home_win", "probability": .10, "outcome": False},
            {"prediction_id": "f2", "sport": "football", "market": "draw", "probability": .20, "outcome": True},
            {"prediction_id": "f2", "sport": "football", "market": "away_win", "probability": .70, "outcome": False},
            {"prediction_id": "b1", "sport": "basketball", "market": "home_win", "probability": .80, "outcome": True},
            {"prediction_id": "b1", "sport": "basketball", "market": "away_win", "probability": .20, "outcome": False},
            {"prediction_id": "incomplete", "sport": "football", "market": "home_win", "probability": .90, "outcome": True},
        ]
        result = calculate_winner_metrics(rows)
        self.assertEqual(result["count"], 3)
        self.assertAlmostEqual(result["accuracy"], 2 / 3)
        self.assertEqual(result["by_sport"]["football"]["count"], 2)
        self.assertEqual(result["by_sport"]["basketball"]["count"], 1)
        self.assertEqual(result["excluded_incomplete_or_invalid_fixtures"], 1)
        self.assertEqual(len(result["accuracy_ci_95"]), 2)
        self.assertLessEqual(result["accuracy_ci_95"][0], result["accuracy"])
        self.assertGreaterEqual(result["accuracy_ci_95"][1], result["accuracy"])
        threshold70 = result["confidence_threshold_performance"]["0.70"]
        self.assertEqual(threshold70["overall"]["count"], 2)
        self.assertAlmostEqual(threshold70["overall"]["accuracy"], 0.5)
        self.assertEqual(threshold70["by_sport"]["football"]["count"], 1)
        self.assertEqual(threshold70["by_sport"]["basketball"]["count"], 1)
        self.assertEqual(result["confidence_threshold_performance"]["0.80"]["overall"]["count"], 1)


class LearningEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.engine = LearningEngine(root/"predictions.jsonl", root/"settlements.jsonl",
                                     root/"history.jsonl", root/"state.json",
                                     minimum_holdout=20, minimum_improvement=.01)

    def tearDown(self):
        self.temp.cleanup()

    def test_rejects_candidate_without_sufficient_holdout(self):
        result = self.engine.promote_candidate({"football_home_advantage": 1.1},
            baseline_holdout_log_loss=.60, candidate_holdout_log_loss=.55,
            holdout_prediction_count=19, validation_note="Holdout yeterli değil")
        self.assertEqual(result["decision"], "REJECTED")
        self.assertEqual(self.engine._load_state()["active_parameters"], {})

    def test_promotes_only_if_holdout_improves_by_margin(self):
        result = self.engine.promote_candidate({"football_home_advantage": 1.1},
            baseline_holdout_log_loss=.60, candidate_holdout_log_loss=.57,
            holdout_prediction_count=30, validation_note="Ayrılmış holdout seti")
        self.assertEqual(result["decision"], "PROMOTED")
        self.assertEqual(self.engine._load_state()["active_parameters"]["football_home_advantage"], 1.1)

    def test_rollback_restores_previous_parameters(self):
        self.engine.promote_candidate({"football_home_advantage": 1.1},
            baseline_holdout_log_loss=.60, candidate_holdout_log_loss=.57,
            holdout_prediction_count=30, validation_note="Ayrılmış holdout seti")
        state = self.engine.rollback(reason="Canlı izleme performans düşüşü")
        self.assertEqual(state["active_parameters"], {})
        self.assertEqual(state["active_version"], "baseline-1")
        with self.assertRaises(DataValidationError):
            self.engine.rollback(reason="Aynı sürümü tekrar geri alamaz")

    def test_out_of_bounds_parameter_rejected(self):
        with self.assertRaises(DataValidationError):
            self.engine.promote_candidate({"football_home_advantage": 9.0},
                baseline_holdout_log_loss=.6, candidate_holdout_log_loss=.5,
                holdout_prediction_count=100, validation_note="Test")

    def test_learning_metrics_count_duplicate_event_only_once(self):
        prediction_one = {
            "prediction_id": "prediction-one", "fixture_identity": "id-one",
            "status": "PENDING", "sport": "football", "home_name": "Home",
            "away_name": "Away", "competition": "League",
            "kickoff": "2026-01-01T18:00:00+00:00",
            "recorded_at": "2026-01-01T10:00:00+00:00",
            "profile": "default", "model_version": "football-v1",
            "probabilities": {"home_win": 0.65},
        }
        prediction_two = {
            **prediction_one,
            "prediction_id": "prediction-two", "fixture_identity": "id-two",
            "recorded_at": "2026-01-01T10:05:00+00:00",
            "probabilities": {"home_win": 0.91},
        }
        settlement = {
            "prediction_id": "prediction-two", "fixture_identity": "id-two",
            "sport": "football", "status": "SETTLED",
            "settled_at": "2026-01-01T21:00:00+00:00",
            "actual_outcomes": {"home_win": True},
        }
        self.engine.predictions_path.write_text(
            json.dumps(prediction_one) + "\n" + json.dumps(prediction_two) + "\n",
            encoding="utf-8",
        )
        self.engine.settlements_path.write_text(
            json.dumps(settlement) + "\n", encoding="utf-8"
        )

        report = self.engine.evaluate()
        observations = self.engine.observations()

        self.assertEqual(report["settled_prediction_count"], 1)
        self.assertEqual(report["market_observation_count"], 1)
        self.assertEqual(observations[0]["prediction_id"], "prediction-one")
        self.assertEqual(observations[0]["probability"], 0.65)
        self.assertEqual(report["deduplication"]["duplicate_event_groups"], 1)
        self.assertEqual(report["deduplication"]["duplicate_prediction_records"], 1)
        self.assertEqual(report["winner_performance"]["count"], 0)

    def test_evaluation_reports_fixture_level_winner_accuracy_by_sport(self):
        predictions = [
            {
                "prediction_id": "football-one", "fixture_identity": "fixture-football-one",
                "status": "PENDING", "sport": "football", "home_name": "Home A",
                "away_name": "Away A", "competition": "League A",
                "kickoff": "2026-01-01T18:00:00+00:00",
                "recorded_at": "2026-01-01T10:00:00+00:00",
                "profile": "default", "model_version": "football-v1",
                "probabilities": {"home_win": .60, "draw": .25, "away_win": .15},
            },
            {
                "prediction_id": "football-two", "fixture_identity": "fixture-football-two",
                "status": "PENDING", "sport": "football", "home_name": "Home B",
                "away_name": "Away B", "competition": "League A",
                "kickoff": "2026-01-02T18:00:00+00:00",
                "recorded_at": "2026-01-02T10:00:00+00:00",
                "profile": "default", "model_version": "football-v1",
                "probabilities": {"home_win": .10, "draw": .20, "away_win": .70},
            },
            {
                "prediction_id": "basketball-one", "fixture_identity": "fixture-basketball-one",
                "status": "PENDING", "sport": "basketball", "home_name": "Home C",
                "away_name": "Away C", "competition": "League B",
                "kickoff": "2026-01-03T18:00:00+00:00",
                "recorded_at": "2026-01-03T10:00:00+00:00",
                "profile": "default", "model_version": "basketball-v1",
                "probabilities": {"home_win": .80, "away_win": .20},
            },
        ]
        settlements = [
            {
                "prediction_id": "football-one", "fixture_identity": "fixture-football-one",
                "sport": "football", "status": "SETTLED",
                "settled_at": "2026-01-01T21:00:00+00:00",
                "actual_outcomes": {"home_win": True, "draw": False, "away_win": False},
            },
            {
                "prediction_id": "football-two", "fixture_identity": "fixture-football-two",
                "sport": "football", "status": "SETTLED",
                "settled_at": "2026-01-02T21:00:00+00:00",
                "actual_outcomes": {"home_win": False, "draw": True, "away_win": False},
            },
            {
                "prediction_id": "basketball-one", "fixture_identity": "fixture-basketball-one",
                "sport": "basketball", "status": "SETTLED",
                "settled_at": "2026-01-03T21:00:00+00:00",
                "actual_outcomes": {"home_win": True, "away_win": False},
            },
        ]
        self.engine.predictions_path.write_text(
            "\n".join(json.dumps(row) for row in predictions) + "\n", encoding="utf-8"
        )
        self.engine.settlements_path.write_text(
            "\n".join(json.dumps(row) for row in settlements) + "\n", encoding="utf-8"
        )
        report = self.engine.evaluate()
        winner = report["winner_performance"]
        self.assertEqual(winner["count"], 3)
        self.assertAlmostEqual(winner["accuracy"], 2 / 3)
        self.assertEqual(winner["by_sport"]["football"]["count"], 2)
        self.assertEqual(winner["by_sport"]["basketball"]["count"], 1)
        self.assertEqual(winner["excluded_incomplete_or_invalid_fixtures"], 0)
        retention = report["grouped_metric_retention"]
        self.assertEqual(retention["total_groups"], 5)
        self.assertEqual(retention["stored_groups"], 0)
        self.assertEqual(retention["suppressed_low_sample_groups"], 5)
        self.assertEqual(retention["minimum_observations_per_group"], 5)
        self.assertEqual(
            retention["grouping_dimensions"],
            ["sport", "competition", "market", "model_version"],
        )

    def test_qualified_recommendation_hit_rate_uses_only_persisted_gated_picks(self):
        kickoff = "2026-01-01T18:00:00+00:00"
        captured = "2026-01-01T17:50:00+00:00"
        recorded = "2026-01-01T17:55:00+00:00"
        def candidate(identity):
            return {
                "fixture_identity": identity, "model_version": "football-v1",
                "sport": "football", "home": "Home", "away": "Away",
                "competition": "League", "kickoff": kickoff, "market": "home_win",
                "mbs": 1, "probability": .75, "decimal_odds": 2.0,
                "edge": .25, "expected_value_per_unit": .5,
                "monte_carlo_probability": .74, "stress_test_probability": .73,
                "bootstrap_probability": .76, "bootstrap_interval_95": [.71, .81],
                "data_quality": 75, "odds_source": "iddaa.com:sportsbookv2",
                "odds_captured_at": captured, "odds_valid_until": "2026-01-01T18:05:00+00:00",
                "odds_parity_verified": True, "selected_quote_verified": True,
            }
        candidates = [candidate("sportscore:football:one"), candidate("sportscore:football:two")]
        recorded_result = self.engine.record_recommendations(candidates, recorded_at=recorded)
        self.assertEqual(recorded_result, {"appended": 2, "skipped": 0})
        duplicate_result = self.engine.record_recommendations(candidates, recorded_at=recorded)
        self.assertEqual(duplicate_result, {"appended": 0, "skipped": 2})
        settlements = [
            {"fixture_identity": "sportscore:football:one", "sport": "football",
             "status": "SETTLED", "actual_outcomes": {"home_win": True}},
            {"fixture_identity": "sportscore:football:two", "sport": "football",
             "status": "SETTLED", "actual_outcomes": {"home_win": False}},
        ]
        self.engine.settlements_path.write_text(
            "\n".join(json.dumps(row) for row in settlements) + "\n", encoding="utf-8"
        )
        metrics = self.engine.recommendation_performance()
        self.assertEqual(metrics["qualified_recommendations"], 2)
        self.assertEqual(metrics["settled_qualified_recommendations"], 2)
        self.assertEqual(metrics["wins"], 1)
        self.assertEqual(metrics["losses"], 1)
        self.assertEqual(metrics["hit_rate"], .5)
        self.assertEqual(metrics["net_units"], 0.0)
        self.assertEqual(metrics["roi"], 0.0)

    def test_unqualified_assessments_do_not_enter_recommendation_hit_rate(self):
        candidate = {
            "fixture_identity": "fixture-1", "model_version": "football-v1",
            "sport": "football", "home": "Home", "away": "Away",
            "competition": "League", "kickoff": "2026-01-01T18:00:00+00:00",
            "market": "home_win", "mbs": 1, "probability": .69,
            "decimal_odds": 2.0, "edge": .1, "expected_value_per_unit": .2,
            "monte_carlo_probability": .72, "stress_test_probability": .73,
            "bootstrap_probability": .74, "bootstrap_interval_95": [.71, .80],
            "data_quality": 95, "odds_source": "iddaa.com:sportsbookv2",
            "odds_captured_at": "2026-01-01T17:50:00+00:00",
            "odds_parity_verified": True, "selected_quote_verified": True,
        }
        result = self.engine.record_recommendations(
            [candidate], recorded_at="2026-01-01T17:55:00+00:00"
        )
        self.assertEqual(result["appended"], 0)
        metrics = self.engine.recommendation_performance()
        self.assertEqual(metrics["qualified_recommendations"], 0)
        self.assertIsNone(metrics["hit_rate"])

    def test_report_separates_market_accuracy_from_qualified_bet_hit_rate(self):
        report = build_daily_report(
            engine_version="8.0.0", generated_at="2026-01-01T00:00:00+00:00",
            football_fixtures=0, basketball_fixtures=0, eligible=0,
            blocked_quality=0, analysis_errors=0, saved_predictions=0,
            performance={
                "settled_prediction_count": 10, "market_observation_count": 100,
                "overall": {"brier": .2, "log_loss": .6, "accuracy": .74},
                "grouped_metric_retention": {
                    "minimum_observations_per_group": 5,
                    "total_groups": 5,
                    "stored_groups": 0,
                    "suppressed_low_sample_groups": 5,
                },
                "winner_performance": {
                    "count": 20, "accuracy": .75, "accuracy_ci_95": [.53, .89],
                    "mean_top_probability": .72, "brier": .19, "log_loss": .51,
                    "by_sport": {
                        "football": {"count": 12, "accuracy": .75, "accuracy_ci_95": [.47, .91]},
                        "basketball": {"count": 8, "accuracy": .75, "accuracy_ci_95": [.41, .93]},
                    },
                    "confidence_threshold_performance": {
                        "0.70": {
                            "overall": {"count": 10, "accuracy": .8, "accuracy_ci_95": [.49, .94]},
                            "by_sport": {
                                "football": {"count": 6, "accuracy": 5/6},
                                "basketball": {"count": 4, "accuracy": .75},
                            },
                        },
                        "0.80": {
                            "overall": {"count": 3, "accuracy": 1.0, "accuracy_ci_95": [.44, 1.0]},
                            "by_sport": {
                                "football": {"count": 1, "accuracy": 1.0},
                                "basketball": {"count": 2, "accuracy": 1.0},
                            },
                        },
                    },
                },
                "early_warning": {"ready": True},
                "qualified_recommendation_performance": {
                    "qualified_recommendations": 0, "settled_qualified_recommendations": 0,
                    "pending_qualified_recommendations": 0, "hit_rate": None,
                    "wins": 0, "losses": 0, "net_units": None, "roi": None,
                    "definition": "fully gated picks only", "note": "not enough picks",
                },
            },
        )
        self.assertIn("0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.74", report)
        self.assertIn("Ayrıntılı lig/pazar arşivi: 0/5 grup saklandı", report)
        self.assertIn("Genel performans puanları tüm gözlemleri içerir.", report)
        self.assertIn("Maç sonucu tahmini güvenilirliği", report)
        self.assertIn("yeni çalıştırılan tekrar sayısı değildir", report)
        self.assertIn("Tam ve doğrulanmış kazanan dağılımı olan maç: 20", report)
        self.assertIn("Football: n=12", report)
        self.assertIn("Model güveni >= 70%: n=10", report)
        self.assertIn("Football >= 70%: n=6", report)
        self.assertIn("Model güveni >= 80%: n=3", report)
        self.assertIn("Kazanma oranı: HESAPLANAMADI", report)
        self.assertIn("Yalnızca tüm güvenlik kapılarını geçen bahis önerileri", report)


    def test_evaluation_without_records_is_empty_not_fake(self):
        report = self.engine.evaluate()
        self.assertEqual(report["settled_prediction_count"], 0)
        self.assertIsNone(report["overall"]["brier"])


if __name__ == "__main__":
    unittest.main()
