"""Unit tests for V8.0 core contracts; standard-library unittest only."""

import unittest
from datetime import datetime, timezone

from scripts.engine.errors import IdentityError, DataValidationError
from scripts.engine.schemas import Fixture, DataQuality
from scripts.engine.validation import (
    provider_match_id,
    parse_aware_datetime,
    validate_probability_distribution,
)


class EngineCoreTests(unittest.TestCase):
    def test_provider_identity_is_never_synthesized(self):
        with self.assertRaises(IdentityError):
            provider_match_id({"home": "A", "away": "B", "time": "18:00"})

    def test_supported_provider_id_alias(self):
        self.assertEqual(provider_match_id({"matchId": 123}), "123")

    def test_fixture_requires_timezone_and_real_identity(self):
        fixture = Fixture(
            sport="FOOTBALL",
            home_name="Home",
            away_name="Away",
            competition="League",
            kickoff=datetime(2027, 1, 1, 18, tzinfo=timezone.utc),
            provider="SportScore",
            provider_match_id="abc-123",
        )
        self.assertEqual(fixture.identity, "sportscore:football:abc-123")
        with self.assertRaises(ValueError):
            Fixture(
                sport="football", home_name="A", away_name="B",
                competition="League", kickoff=datetime(2027, 1, 1),
                provider="SportScore", provider_match_id="abc",
            )

    def test_quality_cannot_mark_low_score_eligible(self):
        with self.assertRaises(ValueError):
            DataQuality(score=74, eligible=True)

    def test_probability_distribution_must_sum_to_one(self):
        valid = validate_probability_distribution(
            {"home": 0.5, "draw": 0.25, "away": 0.25},
            ("home", "draw", "away"),
        )
        self.assertEqual(sum(valid.values()), 1.0)
        with self.assertRaises(DataValidationError):
            validate_probability_distribution(
                {"home": 0.5, "draw": 0.2, "away": 0.2},
                ("home", "draw", "away"),
            )

    def test_iso_datetime_is_normalized_to_utc(self):
        parsed = parse_aware_datetime("2027-01-01T21:00:00+03:00")
        self.assertEqual(parsed.hour, 18)
        self.assertEqual(parsed.tzinfo, timezone.utc)


if __name__ == "__main__":
    unittest.main()
