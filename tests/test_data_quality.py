"""Offline tests for deterministic data-quality scoring."""
import unittest
from datetime import datetime, timedelta, timezone

from scripts.engine.data.quality import TeamHistoryQuality, assess_data_quality
from scripts.engine.errors import DataValidationError
from scripts.engine.schemas import Fixture

UTC = timezone.utc
NOW = datetime(2027, 1, 1, 12, tzinfo=UTC)


def fixture():
    return Fixture(
        sport="football", home_name="Home", away_name="Away",
        competition="League", kickoff=NOW + timedelta(days=1),
        provider="SportScore", provider_match_id="real-123",
    )


def strong_history():
    return TeamHistoryQuality(
        matches=10, latest_match_at=NOW - timedelta(days=5),
        scored_mean=1.8, conceded_mean=0.9,
        scored_std=0.5, conceded_std=0.4,
    )


class DataQualityTests(unittest.TestCase):
    def test_high_quality_data_is_eligible(self):
        result = assess_data_quality(
            fixture(), strong_history(), strong_history(),
            source_fetched_at=NOW - timedelta(hours=1), now=NOW,
            independently_verified=True,
        )
        self.assertEqual(result.score, 100)
        self.assertTrue(result.eligible)

    def test_missing_independent_verification_reduces_score(self):
        result = assess_data_quality(
            fixture(), strong_history(), strong_history(),
            source_fetched_at=NOW - timedelta(hours=1), now=NOW,
            independently_verified=False,
        )
        self.assertEqual(result.score, 95)
        self.assertTrue(result.eligible)

    def test_low_history_quality_is_not_eligible(self):
        weak = TeamHistoryQuality(
            matches=2, latest_match_at=NOW - timedelta(days=200),
            scored_mean=1.0, conceded_mean=1.0,
        )
        result = assess_data_quality(
            fixture(), weak, weak, source_fetched_at=NOW - timedelta(hours=2),
            now=NOW, independently_verified=False,
        )
        self.assertLess(result.score, 75)
        self.assertFalse(result.eligible)

    def test_one_team_below_three_matches_is_hard_blocked_even_when_score_is_high(self):
        weak_recent = TeamHistoryQuality(
            matches=2, latest_match_at=NOW - timedelta(days=5),
            scored_mean=1.4, conceded_mean=1.1,
            scored_std=0.4, conceded_std=0.3,
        )
        result = assess_data_quality(
            fixture(), strong_history(), weak_recent,
            source_fetched_at=NOW - timedelta(hours=1), now=NOW,
            independently_verified=False,
        )
        self.assertGreaterEqual(result.score, 80)
        self.assertFalse(result.eligible)
        self.assertTrue(any("en az 3 tamamlanmış geçmiş maç gerekli" in note for note in result.notes))

    def test_stale_source_is_hard_blocked(self):
        result = assess_data_quality(
            fixture(), strong_history(), strong_history(),
            source_fetched_at=NOW - timedelta(days=8), now=NOW,
            independently_verified=True,
        )
        self.assertFalse(result.eligible)
        self.assertTrue(any("7 günden eski" in note for note in result.notes))

    def test_future_source_timestamp_is_blocked(self):
        result = assess_data_quality(
            fixture(), strong_history(), strong_history(),
            source_fetched_at=NOW + timedelta(hours=1), now=NOW,
            independently_verified=True,
        )
        self.assertFalse(result.eligible)

    def test_minimum_score_cannot_be_lowered_below_75(self):
        with self.assertRaises(DataValidationError):
            assess_data_quality(
                fixture(), strong_history(), strong_history(),
                source_fetched_at=NOW, now=NOW, minimum_score=74,
            )

    def test_score_of_75_is_eligible_at_75_point_threshold(self):
        moderate_history = TeamHistoryQuality(
            matches=5, latest_match_at=NOW - timedelta(days=100),
            scored_mean=1.5, conceded_mean=1.0,
        )
        result = assess_data_quality(
            fixture(), moderate_history, moderate_history,
            source_fetched_at=NOW - timedelta(hours=1), now=NOW,
            independently_verified=False, minimum_score=75,
        )
        self.assertEqual(result.score, 75)
        self.assertTrue(result.eligible)

    def test_score_of_exactly_80_is_eligible(self):
        complete_history = TeamHistoryQuality(
            matches=5, latest_match_at=NOW - timedelta(days=5),
            scored_mean=1.5, conceded_mean=1.0,
            scored_std=0.5, conceded_std=0.4,
        )
        partial_history = TeamHistoryQuality(
            matches=5, latest_match_at=NOW - timedelta(days=5),
            scored_mean=1.4, conceded_mean=1.1,
        )
        result = assess_data_quality(
            fixture(), complete_history, partial_history,
            source_fetched_at=NOW - timedelta(days=4), now=NOW,
            independently_verified=True, minimum_score=80,
        )
        self.assertEqual(result.score, 80)
        self.assertTrue(result.eligible)

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaises(DataValidationError):
            assess_data_quality(
                fixture(), strong_history(), strong_history(),
                source_fetched_at=datetime(2027, 1, 1), now=NOW,
            )


if __name__ == "__main__":
    unittest.main()
