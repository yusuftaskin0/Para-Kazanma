"""Offline tests for basketball data normalization and results."""
import unittest
from datetime import timezone

from scripts.engine.data.basketball import BasketballDataService
from scripts.engine.errors import DataValidationError, IdentityError


class FakeClient:
    def __init__(self, rows=None, history=None):
        self.rows = rows or []
        self.history = history or []

    def get_fixtures_range(self, **kwargs):
        self.kwargs = kwargs
        return self.rows

    def get_team_matches(self, sport, slug, limit):
        self.history_args = (sport, slug, limit)
        return {"matches": self.history}


class BasketballDataTests(unittest.TestCase):
    def setUp(self):
        self.valid = {
            "id": "bb-123",
            "homeTeam": {"name": "Boston Celtics"},
            "awayTeam": {"name": "New York Knicks"},
            "league": {"name": "NBA"},
            "startTime": "2027-01-02T20:00:00-05:00",
        }

    def test_normalizes_fixture(self):
        fixture = BasketballDataService.normalize_fixture(self.valid)
        self.assertEqual(fixture.sport, "basketball")
        self.assertEqual(fixture.home_name, "Boston Celtics")
        self.assertEqual(fixture.competition, "NBA")
        self.assertEqual(fixture.kickoff.tzinfo, timezone.utc)

    def test_rejects_missing_provider_id(self):
        raw = dict(self.valid)
        raw.pop("id")
        with self.assertRaises(IdentityError):
            BasketballDataService.normalize_fixture(raw)

    def test_rejects_missing_required_fields_and_naive_time(self):
        raw = dict(self.valid)
        raw.pop("league")
        with self.assertRaises(DataValidationError):
            BasketballDataService.normalize_fixture(raw)
        raw = dict(self.valid, startTime="2027-01-02T20:00:00")
        with self.assertRaises(DataValidationError):
            BasketballDataService.normalize_fixture(raw)

    def test_unix_milliseconds(self):
        raw = dict(self.valid, startTime=1798920000000)
        fixture = BasketballDataService.normalize_fixture(raw)
        self.assertEqual(fixture.kickoff.tzinfo, timezone.utc)

    def test_fixture_service_uses_basketball_endpoint_and_deduplicates(self):
        client = FakeClient([self.valid, self.valid])
        fixtures = BasketballDataService(client).upcoming("2027-01-02", "2027-01-02")
        self.assertEqual(len(fixtures), 1)
        self.assertEqual(client.kwargs["sport"], "basketball")

    def test_completed_score_requires_finished_status(self):
        row = dict(self.valid, status="finished", score={"home": 112, "away": 105})
        results = BasketballDataService(FakeClient([row])).finished("2027-01-02", "2027-01-02")
        self.assertEqual(len(results), 1)
        self.assertEqual((results[0].home_score, results[0].away_score), (112, 105))

    def test_rejects_tied_or_missing_scores(self):
        tied = dict(self.valid, status="finished", score={"home": 100, "away": 100})
        missing = dict(self.valid, status="finished")
        results = BasketballDataService(FakeClient([tied, missing])).finished("2027-01-02", "2027-01-02")
        self.assertEqual(results, [])

    def test_team_history_passes_basketball_sport(self):
        history = [{"id": "prev-1"}]
        client = FakeClient(history=history)
        service = BasketballDataService(client)
        self.assertEqual(service.team_history("boston-celtics", 12), history)
        self.assertEqual(client.history_args, ("basketball", "boston-celtics", 12))


if __name__ == "__main__":
    unittest.main()
