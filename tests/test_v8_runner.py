"""Tests for V8 orchestration's strict historical data parsing."""
from datetime import datetime, timezone
from scripts.engine.runner import summarize_team_history, extract_team_slug
from scripts.engine.data.football import FootballDataService
from scripts.engine.data.basketball import BasketballDataService
from scripts.engine.errors import DataSourceError
from scripts.engine.schemas import Fixture


def test_team_history_uses_finished_matches_and_correct_team_side():
    rows = [
        {"status": "finished", "home": {"name": "Home"}, "away": {"name": "Other"},
         "score": {"home": 3, "away": 1}, "start_time": "2026-12-01T12:00:00Z"},
        {"status": "upcoming", "home": {"name": "Home"}, "away": {"name": "Other"},
         "score": {"home": 9, "away": 0}, "start_time": "2026-12-02T12:00:00Z"},
        {"status": "finished", "home": {"name": "Other"}, "away": {"name": "Home"},
         "score": {"home": 2, "away": 4}, "start_time": "2026-12-03T12:00:00Z"},
    ]
    summary, scored, conceded = summarize_team_history(rows, "Home")
    assert summary.matches == 2
    assert scored == [3.0, 4.0]
    assert conceded == [1.0, 2.0]
    assert summary.latest_match_at == datetime(2026, 12, 3, 12, tzinfo=timezone.utc)


def test_team_history_excludes_future_finished_rows_as_of_run_time():
    as_of = datetime(2026, 12, 20, 12, tzinfo=timezone.utc)
    rows = [
        {"status": "finished", "home": {"name": "Home"}, "away": {"name": "Other"},
         "score": {"home": 2, "away": 1}, "start_time": "2026-12-19T12:00:00Z"},
        {"status": "finished", "home": {"name": "Other"}, "away": {"name": "Home"},
         "score": {"home": 9, "away": 0}, "start_time": "2026-12-21T12:00:00Z"},
    ]
    summary, scored, conceded = summarize_team_history(rows, "Home", as_of=as_of)
    assert summary.matches == 1
    assert scored == [2.0]
    assert conceded == [1.0]
    assert summary.latest_match_at == datetime(2026, 12, 19, 12, tzinfo=timezone.utc)


def test_team_slug_requires_explicit_provider_slug():
    fixture = Fixture(
        "football", "Home", "Away", "League",
        datetime(2026, 12, 20, tzinfo=timezone.utc),
        "SportScore", "123",
        {"home": {"name": "Home", "slug": "home-fc"}, "away": {"name": "Away"}},
    )
    assert extract_team_slug(fixture, "home") == "home-fc"
    assert extract_team_slug(fixture, "away") is None



class _FailingHistoryClient:
    def get_team_matches(self, sport, slug, limit):
        raise RuntimeError("HTTP 429: provider rate limit")


def test_football_team_history_preserves_provider_error_detail():
    service = FootballDataService(_FailingHistoryClient())
    try:
        service.team_history("team-slug")
    except DataSourceError as exc:
        assert "HTTP 429" in str(exc)
        assert "provider rate limit" in str(exc)
    else:
        raise AssertionError("DataSourceError bekleniyordu.")


def test_basketball_team_history_preserves_provider_error_detail():
    service = BasketballDataService(_FailingHistoryClient())
    try:
        service.team_history("team-slug")
    except DataSourceError as exc:
        assert "HTTP 429" in str(exc)
        assert "provider rate limit" in str(exc)
    else:
        raise AssertionError("DataSourceError bekleniyordu.")
