"""Tests for learning metrics and guarded parameter promotion/rollback."""
from pathlib import Path
import json
import tempfile
import unittest

from scripts.engine.errors import DataValidationError
from scripts.engine.learning.metrics import calculate_metrics, grouped_metrics
from scripts.engine.learning.engine import LearningEngine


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
            json.dumps(prediction_one) + "\\n" + json.dumps(prediction_two) + "\\n",
            encoding="utf-8",
        )
        self.engine.settlements_path.write_text(
            json.dumps(settlement) + "\\n", encoding="utf-8"
        )

        report = self.engine.evaluate()
        observations = self.engine.observations()

        self.assertEqual(report["settled_prediction_count"], 1)
        self.assertEqual(report["market_observation_count"], 1)
        self.assertEqual(observations[0]["prediction_id"], "prediction-one")
        self.assertEqual(observations[0]["probability"], 0.65)
        self.assertEqual(report["deduplication"]["duplicate_event_groups"], 1)
        self.assertEqual(report["deduplication"]["duplicate_prediction_records"], 1)

    def test_evaluation_without_records_is_empty_not_fake(self):
        report = self.engine.evaluate()
        self.assertEqual(report["settled_prediction_count"], 0)
        self.assertIsNone(report["overall"]["brier"])


if __name__ == "__main__":
    unittest.main()
