"""Tests for learning metrics and guarded parameter promotion/rollback."""
import math
from pathlib import Path
import json
import tempfile
import unittest

from scripts.engine.errors import DataValidationError
from scripts.engine.learning.metrics import calculate_metrics, grouped_metrics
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

    def test_grouped_by_sport_league_and_market(self):
        rows = [{"sport": "football", "competition": "League A", "market": "home_win", "probability": .7, "outcome": 1}]
        self.assertIn("football|League A|home_win", grouped_metrics(rows))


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


    def test_match_result_scorecard_counts_one_canonical_outcome_per_sport(self):
        predictions = [
            {
                "prediction_id": "football-match-1", "fixture_identity": "sportscore:football:1",
                "status": "PENDING", "sport": "football", "home_name": "Home FC",
                "away_name": "Away FC", "competition": "League A",
                "kickoff": "2026-01-01T18:00:00+00:00",
                "recorded_at": "2026-01-01T10:00:00+00:00", "profile": "default",
                "model_version": "football-v1",
                "probabilities": {"home_win": 0.70, "draw": 0.20, "away_win": 0.10},
            },
            {
                "prediction_id": "basketball-match-1", "fixture_identity": "sportscore:basketball:1",
                "status": "PENDING", "sport": "basketball", "home_name": "Home BC",
                "away_name": "Away BC", "competition": "League B",
                "kickoff": "2026-01-02T18:00:00+00:00",
                "recorded_at": "2026-01-02T10:00:00+00:00", "profile": "default",
                "model_version": "basketball-v1",
                "probabilities": {"home_win": 0.80, "away_win": 0.20},
            },
        ]
        settlements = [
            {
                "prediction_id": "football-match-1", "fixture_identity": "sportscore:football:1",
                "sport": "football", "status": "SETTLED",
                "settled_at": "2026-01-01T21:00:00+00:00",
                "actual_outcomes": {"home_win": True, "draw": False, "away_win": False},
            },
            {
                "prediction_id": "basketball-match-1", "fixture_identity": "sportscore:basketball:1",
                "sport": "basketball", "status": "SETTLED",
                "settled_at": "2026-01-02T21:00:00+00:00",
                "actual_outcomes": {"home_win": False, "away_win": True},
            },
        ]
        self.engine.predictions_path.write_text(
            "\n".join(json.dumps(row) for row in predictions) + "\n", encoding="utf-8"
        )
        self.engine.settlements_path.write_text(
            "\n".join(json.dumps(row) for row in settlements) + "\n", encoding="utf-8"
        )

        evaluation = self.engine.evaluate()
        result = evaluation["match_result_performance"]["by_sport"]
        football = result["football"]
        basketball = result["basketball"]
        self.assertEqual(football["unique_match_count"], 1)
        self.assertEqual(football["accuracy"], 1.0)
        self.assertAlmostEqual(football["multiclass_brier"], 0.14)
        self.assertEqual(football["at_least_70_percent"]["unique_match_count"], 1)
        self.assertEqual(football["confidence_bands"][3]["unique_match_count"], 1)
        self.assertEqual(basketball["unique_match_count"], 1)
        self.assertEqual(basketball["accuracy"], 0.0)
        self.assertAlmostEqual(basketball["multiclass_brier"], 1.28)
        self.assertAlmostEqual(basketball["log_loss"], -math.log(0.20))
        self.assertEqual(evaluation["grouped_metric_retention"]["total_groups"], 5)
        self.assertEqual(evaluation["grouped_metric_retention"]["stored_groups"], 0)
        self.assertEqual(evaluation["grouped_metric_retention"]["suppressed_low_sample_groups"], 5)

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
                "match_result_performance": {
                    "by_sport": {
                        "football": {
                            "unique_match_count": 5, "accuracy": .8,
                            "multiclass_brier": .3, "log_loss": .5,
                            "at_least_70_percent": {
                                "unique_match_count": 2, "accuracy": 1.0, "mean_top_probability": .78
                            },
                            "confidence_bands": []
                        }
                    }
                },
                "grouped_metric_retention": {
                    "stored_groups": 10, "total_groups": 30,
                    "suppressed_low_sample_groups": 20, "minimum_observations_per_group": 5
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
        self.assertIn("Tekil maç sonucu tahmin başarısı", report)
        self.assertIn("Kazanma oranı: HESAPLANAMADI", report)
        self.assertIn("football: maç=5", report)
        self.assertIn("Tekil maç sonucu tahmin başarısı", report)
        self.assertIn("10/30 grup arşivlendi", report)
        self.assertIn("Yalnızca tüm güvenlik kapılarını geçen bahis önerileri", report)


    def test_evaluation_without_records_is_empty_not_fake(self):
        report = self.engine.evaluate()
        self.assertEqual(report["settled_prediction_count"], 0)
        self.assertIsNone(report["overall"]["brier"])


if __name__ == "__main__":
    unittest.main()
