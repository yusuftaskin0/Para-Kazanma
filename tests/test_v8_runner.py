"""Tests for V8 orchestration's strict historical data parsing."""
from datetime import datetime, timedelta, timezone
from scripts.engine.config import EngineConfig
from scripts.engine.runner import V8DailyRunner, summarize_team_history, extract_team_slug
from scripts.engine.data.football import FootballDataService
from scripts.engine.data.basketball import BasketballDataService
from scripts.engine.data.odds import IddaaOddsSnapshot
from scripts.engine.errors import DataSourceError
from scripts.engine.schemas import Fixture


def test_statistical_report_includes_dino_match_diagnostics():
    report = V8DailyRunner._statistical_report(
        [], [], "2026-12-21T12:00:00+00:00",
        odds_source="dino.markets:iddaa_tr",
        odds_parity_verified=False,
        odds_provider_stats={
            "fixtures_considered": 100,
            "mapped_competition_count": 3,
            "unmapped_competition_count": 1,
            "leagues_queried": 3,
            "events_returned": 20,
            "priced_events_returned": 18,
            "events_identity_matched": 4,
            "fixtures_priced": 2,
            "prices_mapped": 6,
            "event_team_name_mismatch_skipped": 8,
            "event_kickoff_mismatch_skipped": 3,
            "stale_markets_skipped": 2,
            "events_without_usable_markets": 1,
            "unmapped_competitions": ["football:Unknown League"],
        },
    )
    assert "iddaa.com doğrudan market eşleştirme teşhisi" in report
    assert "Takım adı uyuşmazlığı: 8" in report
    assert "Başlama zamanı uyuşmazlığı: 3" in report
    assert "Kullanılabilir fiyatı eşleşen fikstür: 2" in report
    assert "football:Unknown League" in report
    assert "DOĞRULANMADI — EV/value kapalı" in report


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


def test_team_history_deduplicates_identical_finished_fixture_rows():
    kickoff = "2026-12-01T12:00:00Z"
    row = {
        "status": "finished",
        "home": {"name": "Home"},
        "away": {"name": "Other"},
        "competition": {"name": "League"},
        "score": {"home": 3, "away": 1},
        "start_time": kickoff,
    }
    summary, scored, conceded = summarize_team_history([row, dict(row)], "Home")
    assert summary.matches == 1
    assert scored == [3.0]
    assert conceded == [1.0]


def test_team_history_quarantines_conflicting_duplicate_scores():
    base = {
        "status": "finished",
        "home": {"name": "Home"},
        "away": {"name": "Other"},
        "competition": "League",
        "start_time": "2026-12-01T12:00:00Z",
    }
    rows = [
        {**base, "score": {"home": 3, "away": 1}},
        {**base, "score": {"home": 4, "away": 1}},
    ]
    summary, scored, conceded = summarize_team_history(rows, "Home")
    assert summary.matches == 0
    assert scored == []
    assert conceded == []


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



class _ExistingPredictionStore:
    def __init__(self, fixture, *, identity_match=True):
        self.fixture = fixture
        self.identity_match = identity_match

    def existing_prediction_keys(self):
        identity = (
            {(self.fixture.identity, "default", "football-poisson-1.0")}
            if self.identity_match else set()
        )
        event = (
            (self.fixture.sport, self.fixture.home_name.casefold(),
             self.fixture.away_name.casefold(), self.fixture.competition.casefold(),
             self.fixture.kickoff.astimezone(timezone.utc).isoformat(),
             "default", "football-poisson-1.0")
        )
        return identity, ({event} if not self.identity_match else set())

    @staticmethod
    def event_key_for_fixture(fixture, profile, model_version):
        normalize = lambda value: " ".join(str(value).casefold().split())
        return (
            fixture.sport, normalize(fixture.home_name), normalize(fixture.away_name),
            normalize(fixture.competition),
            fixture.kickoff.astimezone(timezone.utc).isoformat(),
            profile, model_version,
        )


def _run_already_saved_fixture(*, identity_match):
    now = datetime(2026, 12, 21, 12, tzinfo=timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(hours=4),
        "SportScore", "saved-provider-id", {},
    )
    client = _FailingHistoryClient()
    store = _ExistingPredictionStore(fixture, identity_match=identity_match)
    runner = V8DailyRunner(
        config=EngineConfig(), client=client, prediction_store=store
    )
    return runner._analyze_sport(
        "football", client, now, fixtures=[fixture]
    )


def test_existing_provider_identity_skips_before_team_history_request():
    results, count, blocked, saved, already_recorded = _run_already_saved_fixture(
        identity_match=True
    )
    assert count == 1
    assert blocked == 0
    assert saved == 0
    assert already_recorded == 1
    assert results[0]["decision"] == "TAHMİN ZATEN KAYITLI"
    assert results[0]["bet_assessment"]["status"] == "EXISTING_IMMUTABLE_RECORD_NOT_REASSESSED"


def test_existing_exact_event_skips_before_team_history_request():
    results, count, blocked, saved, already_recorded = _run_already_saved_fixture(
        identity_match=False
    )
    assert count == 1
    assert blocked == 0
    assert saved == 0
    assert already_recorded == 1
    assert results[0]["decision"] == "TAHMİN ZATEN KAYITLI"


def _saved_prediction_record(fixture):
    return {
        "prediction_id": "saved-prediction-1", "fixture_identity": fixture.identity,
        "status": "PENDING", "profile": "default", "sport": fixture.sport,
        "model_version": "football-poisson-1.0", "home_name": fixture.home_name,
        "away_name": fixture.away_name, "competition": fixture.competition,
        "provider": fixture.provider, "provider_match_id": fixture.provider_match_id,
        "kickoff": fixture.kickoff.isoformat(),
        "data_quality": {"score": 90, "eligible": True},
        "probabilities": {"home_win": 0.72, "draw": 0.15, "away_win": 0.13},
    }


def test_existing_prediction_is_reassessed_with_fresh_exact_iddaa_odds():
    now = datetime.now(timezone.utc)
    fixture = Fixture("football", "Home", "Away", "League", now + timedelta(days=1), "SportScore", "12345", {})
    snapshot = IddaaOddsSnapshot("iddaa.com", now, {("football", "sportscore", "12345"): {"home_win": 1.60}}, source="iddaa.com:sportsbookv2", parity_verified=True)
    runner = V8DailyRunner(config=EngineConfig())
    review = runner._reassess_existing_predictions([_saved_prediction_record(fixture)], [fixture], snapshot)
    assert review["eligible_records"] == 1 and review["priced_records"] == 1
    assert review["odds_required"] == 0
    assert review["status_counts"] == {"VALUE_CANDIDATE_REVIEW": 1}
    statuses, candidates = runner._build_bet_opportunity_summary([], review)
    assert statuses["VALUE_CANDIDATE_REVIEW"] == 1
    assert len(candidates) == 1 and candidates[0]["market"] == "home_win"


def test_existing_prediction_stays_odds_required_without_matching_iddaa_price():
    now = datetime.now(timezone.utc)
    fixture = Fixture("football", "Home", "Away", "League", now + timedelta(days=1), "SportScore", "12345", {})
    runner = V8DailyRunner(config=EngineConfig())
    review = runner._reassess_existing_predictions([_saved_prediction_record(fixture)], [fixture], None)
    assert review["eligible_records"] == 1 and review["priced_records"] == 0
    assert review["odds_required"] == 1
    assert review["status_counts"] == {"ODDS_REQUIRED": 1}
    assert review["reviews"] == []


def test_existing_prediction_reassessment_rejects_material_reschedule():
    now = datetime.now(timezone.utc)
    fixture = Fixture("football", "Home", "Away", "League", now + timedelta(days=1), "SportScore", "12345", {})
    record = _saved_prediction_record(fixture)
    record["kickoff"] = (fixture.kickoff - timedelta(minutes=6)).isoformat()
    snapshot = IddaaOddsSnapshot("iddaa.com", now, {("football", "sportscore", "12345"): {"home_win": 1.60}}, source="iddaa.com:sportsbookv2", parity_verified=True)
    runner = V8DailyRunner(config=EngineConfig())
    review = runner._reassess_existing_predictions([record], [fixture], snapshot)
    assert review["eligible_records"] == 0
    assert review["identity_rejected"] == 1 and review["reviews"] == []