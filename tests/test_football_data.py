"""Football ingestion tests; no network access is required."""
import unittest
from datetime import timezone

from scripts.engine.data.football import FootballDataService
from scripts.engine.errors import DataValidationError, IdentityError


class FakeClient:
    def __init__(self, rows=None, history=None):
        self.rows = rows or []
        self.history = history or []

    def get_fixtures_range(self, **kwargs):
        return self.rows

    def get_team_matches(self, sport, slug, limit):
        return {"matches": self.history}


class FootballDataTests(unittest.TestCase):
    def setUp(self):
        self.valid = {
            "id": "provider-987",
            "home": {"name": "Arsenal"},
            "away": {"name": "Chelsea"},
            "competition": {"name": "Premier League"},
            "start_time": "2027-01-01T20:00:00+03:00",
        }

    def test_normalizes_provider_fixture_and_utc_time(self):
        fixture = FootballDataService.normalize_fixture(self.valid)
        self.assertEqual(fixture.sport, "football")
        self.assertEqual(fixture.home_name, "Arsenal")
        self.assertEqual(fixture.kickoff.tzinfo, timezone.utc)
        self.assertEqual(fixture.identity, "sportscore:football:provider-987")

    def test_rejects_synthetic_identity(self):
        raw = dict(self.valid)
        raw.pop("id")
        with self.assertRaises(IdentityError):
            FootballDataService.normalize_fixture(raw)

    def test_rejects_missing_competition_and_timezone(self):
        raw = dict(self.valid)
        raw.pop("competition")
        with self.assertRaises(DataValidationError):
            FootballDataService.normalize_fixture(raw)
        raw = dict(self.valid, start_time="2027-01-01T20:00:00")
        with self.assertRaises(DataValidationError):
            FootballDataService.normalize_fixture(raw)

    def test_unix_millisecond_timestamp(self):
        raw = dict(self.valid, start_time=1798822800000)
        fixture = FootballDataService.normalize_fixture(raw)
        self.assertEqual(fixture.kickoff.tzinfo, timezone.utc)

    def test_deduplicates_only_by_provider_identity(self):
        service = FootballDataService(FakeClient([self.valid, self.valid]))
        fixtures = service.upcoming("2027-01-01", "2027-01-01")
        self.assertEqual(len(fixtures), 1)

    def test_finished_results_require_scores(self):
        row = dict(self.valid, status="finished", score={"home": 2, "away": 1})
        service = FootballDataService(FakeClient([row]))
        results = service.finished("2027-01-01", "2027-01-01")
        self.assertEqual(len(results), 1)
        self.assertEqual((results[0].home_score, results[0].away_score), (2, 1))

    def test_team_history_is_returned_as_raw_provider_records(self):
        history = [{"id": "old-1", "score": {"home": 1, "away": 0}}]
        service = FootballDataService(FakeClient(history=history))
        self.assertEqual(service.team_history("arsenal", 10), history)


if __name__ == "__main__":
    unittest.main()
