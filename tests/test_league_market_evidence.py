import unittest

from scripts.engine.learning.segments import evaluate_league_market_evidence


class LeagueMarketEvidenceTests(unittest.TestCase):
    def test_chronological_holdout_identifies_improvement_without_claiming_roi(self):
        observations = []
        for index in range(80):
            outcome = 1 if index % 2 == 0 else 0
            probability = 0.90 if outcome else 0.10
            observations.append({
                "sport": "basketball",
                "competition": "League A",
                "market": "home_win",
                "model_version": "basketball-form-venue-2.0",
                "fixture_identity": f"fixture-{index}",
                "recorded_at": f"2026-01-{1 + index // 24:02d}T12:{index % 60:02d}:00+00:00",
                "kickoff": f"2026-01-{1 + index // 24:02d}T18:{index % 60:02d}:00+00:00",
                "probability": probability,
                "outcome": outcome,
            })
        report = evaluate_league_market_evidence(
            observations, [], [], bootstrap_runs=200
        )
        self.assertEqual(report["segment_count"], 1)
        segment = report["segments"][0]
        self.assertEqual(segment["unique_settled_fixtures"], 80)
        self.assertEqual(segment["holdout"]["status"], "HOLDOUT_BEATS_TRAIN_BASELINE")
        self.assertGreater(segment["holdout"]["log_loss_improvement"], 0.005)
        self.assertEqual(segment["qualified_bet_evidence_status"], "INSUFFICIENT_QUALIFIED_BETS")
        self.assertEqual(report["holdout_edge_segments"], 1)
        self.assertEqual(report["positive_roi_evidence_segments"], 0)

    def test_positive_roi_requires_30_qualified_settled_bets_and_positive_ci(self):
        recommendations = []
        settlements = []
        for index in range(30):
            identity = f"bet-{index}"
            outcome = index < 28
            recommendations.append({
                "status": "RECOMMENDED",
                "gates_passed": True,
                "sport": "basketball",
                "competition": "League B",
                "market": "home_win",
                "model_version": "basketball-form-venue-2.0",
                "fixture_identity": identity,
                "decimal_odds": 1.80,
            })
            settlements.append({
                "status": "SETTLED",
                "fixture_identity": identity,
                "actual_outcomes": {"home_win": outcome},
            })
        report = evaluate_league_market_evidence(
            [], recommendations, settlements, bootstrap_runs=1000
        )
        segment = report["segments"][0]
        self.assertEqual(segment["qualified_bets_settled"], 30)
        self.assertEqual(segment["qualified_bet_wins"], 28)
        self.assertAlmostEqual(segment["qualified_bet_roi"], (28 * 0.8 - 2) / 30)
        self.assertEqual(
            segment["qualified_bet_evidence_status"],
            "POSITIVE_ROI_CONFIDENCE_INTERVAL",
        )
        self.assertGreater(segment["qualified_bet_roi_ci_95"][0], 0.0)
        self.assertEqual(report["positive_roi_evidence_segments"], 1)

    def test_small_samples_are_not_labelled_as_successful(self):
        observations = [
            {
                "sport": "basketball",
                "competition": "Small League",
                "market": "away_win",
                "model_version": "basketball-form-venue-2.0",
                "fixture_identity": f"small-{index}",
                "probability": 0.9,
                "outcome": 1,
            }
            for index in range(25)
        ]
        recommendations = [{
            "status": "RECOMMENDED",
            "gates_passed": True,
            "sport": "basketball",
            "competition": "Small League",
            "market": "away_win",
            "model_version": "basketball-form-venue-2.0",
            "fixture_identity": f"small-bet-{index}",
            "decimal_odds": 1.8,
        } for index in range(12)]
        settlements = [{
            "status": "SETTLED",
            "fixture_identity": f"small-bet-{index}",
            "actual_outcomes": {"away_win": True},
        } for index in range(12)]
        report = evaluate_league_market_evidence(
            observations, recommendations, settlements, bootstrap_runs=100
        )
        segment = report["segments"][0]
        self.assertEqual(segment["holdout"]["status"], "INSUFFICIENT_HOLDOUT_SAMPLE")
        self.assertEqual(segment["qualified_bet_evidence_status"], "INSUFFICIENT_QUALIFIED_BETS")
        self.assertEqual(report["holdout_edge_segments"], 0)
        self.assertEqual(report["positive_roi_evidence_segments"], 0)

    def test_conflicting_duplicate_fixture_observation_is_quarantined(self):
        base = {
            "sport": "basketball", "competition": "League C",
            "market": "home_win", "model_version": "basketball-form-venue-2.0",
            "fixture_identity": "duplicate",
            "probability": 0.8, "outcome": 1,
        }
        report = evaluate_league_market_evidence(
            [base, {**base, "probability": 0.2, "outcome": 0}], [], [],
            bootstrap_runs=100,
        )
        self.assertEqual(report["segments"], [])


if __name__ == "__main__":
    unittest.main()
