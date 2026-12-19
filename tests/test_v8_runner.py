"""Tests for V8 orchestration's strict historical data parsing."""
from datetime import datetime, timezone
from scripts.engine.runner import summarize_team_history, extract_team_slug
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


def test_team_slug_requires_explicit_provider_slug():
    fixture = Fixture(
        "football", "Home", "Away", "League",
        datetime(2026, 12, 20, tzinfo=timezone.utc),
        "SportScore", "123",
        {"home": {"name": "Home", "slug": "home-fc"}, "away": {"name": "Away"}},
    )
    assert extract_team_slug(fixture, "home") == "home-fc"
    assert extract_team_slug(fixture, "away") is None
