"""Tests for V8 orchestration's strict historical data parsing."""
from datetime import datetime, timedelta, timezone
from scripts.engine.config import EngineConfig
from scripts.engine.runner import V8DailyRunner, summarize_team_history, extract_team_slug, fixture_simulation_seed, simulation_run_counts
from scripts.engine.models.football import FootballPredictionModel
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
    assert "Dino iddaa_tr yalnızca gölge karşılaştırmasıdır" in report
    assert "Doğrudan iddaa.com akışı:" not in report
    assert "Takım adı uyuşmazlığı: 8" in report
    assert "Başlama zamanı uyuşmazlığı: 3" in report
    assert "Kullanılabilir fiyatı eşleşen fikstür: 2" in report
    assert "football:Unknown League" in report
    assert "DOĞRULANMADI — EV/value kapalı" in report


def test_statistical_report_separates_direct_iddaa_mbs_one_and_two_coverage():
    report = V8DailyRunner._statistical_report(
        [], [], "2026-12-26T12:00:00+00:00",
        odds_source="iddaa.com:sportsbookv2",
        odds_parity_verified=True,
        odds_provider_stats={
            "fixtures_considered": 759,
            "fixtures_priced": 52,
            "events_mbs_one": 65,
            "fixtures_mbs_one_priced": 36,
            "events_mbs_two": 140,
            "fixtures_mbs_two_priced": 16,
        },
    )
    assert "MBS=1 36/65 (55.4%)" in report
    assert "MBS=2 16/140 (11.4%)" in report
    assert "toplam 52/759 SportScore fikstürü (6.9%)" in report
    assert "52/65 MBS=1 etkinliğin" not in report


def test_direct_iddaa_report_separates_parity_from_unverified_source_freshness():
    report = V8DailyRunner._statistical_report(
        [], [], "2026-12-27T20:00:00+00:00",
        odds_source="iddaa.com:sportsbookv2",
        odds_parity_verified=True,
        odds_provider_stats={
            "fixtures_considered": 100,
            "fixtures_priced": 12,
            "events_mbs_one": 10,
            "fixtures_mbs_one_priced": 8,
            "events_mbs_two": 5,
            "fixtures_mbs_two_priced": 4,
            "source_timestamp_verified": False,
            "market_timestamp_available": False,
            "source_timestamp_observation_count": 15,
            "source_timestamp_missing_count": 3,
        },
    )
    assert "iddaa.com doğrudan snapshot/maç-pazar doğrulaması: DOĞRULANDI" in report
    assert "iddaa_tr gölge karşılaştırması ayrı bir tanı raporudur" in report
    assert "Ne HTTP Last-Modified kaynak zamanı ne de güvenilir HTTP yanıt yakalama kanıtı doğrulandı" in report
    assert "EV ve oynanabilir aday üretiminde kullanılamaz" in report
    assert "Kaynak zamanı eksik yanıt sayısı: 3" in report
    assert "doğrulanmış HTTP yanıt yakalama zamanına uygulanır" in report


def test_direct_iddaa_report_shows_verified_source_update_timestamp_separately():
    report = V8DailyRunner._statistical_report(
        [], [], "2026-12-27T20:00:00+00:00",
        odds_source="iddaa.com:sportsbookv2",
        odds_parity_verified=True,
        odds_provider_stats={
            "fixtures_considered": 100,
            "fixtures_priced": 12,
            "events_mbs_one": 10,
            "fixtures_mbs_one_priced": 8,
            "events_mbs_two": 5,
            "fixtures_mbs_two_priced": 4,
            "source_timestamp_verified": True,
            "market_timestamp_available": True,
            "source_timestamp_source": "HTTP Last-Modified",
            "source_timestamp_observation_count": 15,
            "source_timestamp_missing_count": 0,
            "source_updated_at": "2026-12-27T19:58:00+00:00",
            "source_updated_at_oldest_observed": "2026-12-27T19:58:00+00:00",
            "source_updated_at_newest_observed": "2026-12-27T19:59:00+00:00",
        },
    )
    assert "HTTP Last-Modified ile bookmaker kaynak güncelleme zamanı doğrulandı" in report
    assert "15 dakikalık tazelik kapısı bu kaynak zamanına uygulanır" in report
    assert "En eski kaynak güncelleme zamanı: 2026-12-27T19:58:00+00:00" in report
    assert "Kaynak zamanı eksik yanıt sayısı: 0" in report


def test_direct_iddaa_report_labels_response_capture_without_claiming_market_update_time():
    report = V8DailyRunner._statistical_report(
        [], [], "2026-12-27T20:00:00+00:00",
        odds_source="iddaa.com:sportsbookv2",
        odds_parity_verified=True,
        odds_provider_stats={
            "fixtures_considered": 100,
            "fixtures_priced": 12,
            "events_mbs_one": 10,
            "fixtures_mbs_one_priced": 8,
            "events_mbs_two": 5,
            "fixtures_mbs_two_priced": 4,
            "source_timestamp_verified": False,
            "market_timestamp_available": False,
            "response_capture_verified": True,
            "source_timestamp_observation_count": 15,
            "source_timestamp_missing_count": 15,
        },
    )
    assert "Bookmaker Last-Modified zamanı sunulmadı" in report
    assert "HTTP Date/Age/Cache-Control yanıt kanıtı doğrulandı" in report
    assert "marketin son değişim zamanı değildir" in report
    assert "HTTP yanıt yakalama tazeliği: DOĞRULANDI" in report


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


def test_nba_team_history_slugs_expand_only_exact_city_only_slugs():
    def fixture(sport, competition, home_slug, away_slug):
        return Fixture(
            sport, "Home", "Away", competition,
            datetime(2026, 12, 20, tzinfo=timezone.utc),
            "SportScore", "123",
            {
                "home": {"name": "Home", "slug": home_slug},
                "away": {"name": "Away", "slug": away_slug},
            },
        )

    nba_houston = fixture("basketball", "NBA", "houston", "utah")
    assert extract_team_slug(nba_houston, "home") == "houston-rockets"
    assert extract_team_slug(nba_houston, "away") == "utah-jazz"

    non_nba = fixture("basketball", "EuroLeague", "houston", "utah")
    assert extract_team_slug(non_nba, "home") == "houston"
    assert extract_team_slug(non_nba, "away") == "utah"

    football = fixture("football", "Premier League", "houston", "utah")
    assert extract_team_slug(football, "home") == "houston"
    assert extract_team_slug(football, "away") == "utah"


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
    def __init__(self, fixture, *, identity_match=True, records=None):
        self.fixture = fixture
        self.identity_match = identity_match
        self.records = list(records or [])

    def list_records(self):
        return list(self.records)

    def existing_prediction_keys(self, competition_aliases=None):
        identity = (
            {(self.fixture.identity, "default", FootballPredictionModel.VERSION)}
            if self.identity_match else set()
        )
        event = (
            (self.fixture.sport, self.fixture.home_name.casefold(),
             self.fixture.away_name.casefold(), self.fixture.competition.casefold(),
             self.fixture.kickoff.astimezone(timezone.utc).isoformat(),
             "default", FootballPredictionModel.VERSION)
        )
        return identity, ({event} if not self.identity_match else set())

    @staticmethod
    def event_key_for_fixture(fixture, profile, model_version, competition_aliases=None):
        normalize = lambda value: " ".join(str(value).casefold().split())
        aliases = {
            normalize(key): normalize(value)
            for key, value in (competition_aliases or {}).items()
        }
        competition = normalize(fixture.competition)
        return (
            fixture.sport, normalize(fixture.home_name), normalize(fixture.away_name),
            aliases.get(competition, competition),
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


def test_existing_prediction_without_current_odds_surfaces_saved_match_result_forecast():
    results, count, blocked, saved, already_recorded, fixture, client, store = _run_saved_fixture_with_forecast()
    assert count == 1
    assert blocked == 0
    assert saved == 0
    assert already_recorded == 1
    assert results[0]["probabilities"]["away_win"] == 0.74
    assert results[0]["forecast_source"] == "KAYITLI_DEGISMEZ_TAHMIN"
    assert results[0]["forecast_recorded_at"] == "2026-12-20T10:00:00+00:00"
    assert results[0]["bet_assessment"]["status"] == "ODDS_REQUIRED"
    assert results[0]["decision"] == "TAHMİN ZATEN KAYITLI — GÜNCEL İDDAA ORANI YOK"


def _run_saved_fixture_with_forecast():
    now = datetime(2026, 12, 21, 12, tzinfo=timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(hours=4),
        "SportScore", "saved-provider-id", {},
    )
    stored = {
        "prediction_id": "saved-forecast-1",
        "fixture_identity": fixture.identity,
        "profile": "default",
        "model_version": FootballPredictionModel.VERSION,
        "sport": "football",
        "home_name": "Home",
        "away_name": "Away",
        "competition": "League",
        "kickoff": fixture.kickoff.isoformat(),
        "recorded_at": "2026-12-20T10:00:00+00:00",
        "data_quality": {"score": 91},
        "probabilities": {"home_win": 0.16, "draw": 0.10, "away_win": 0.74},
        "simulations": {
            "monte_carlo": {"runs": 500000, "probabilities": {"home_win": 0.17, "draw": 0.10, "away_win": 0.73}},
            "stress_test": {"runs": 250000, "probabilities": {"home_win": 0.19, "draw": 0.12, "away_win": 0.69}},
            "bootstrap": {
                "runs": 50000,
                "probabilities": {"home_win": 0.16, "draw": 0.11, "away_win": 0.73},
                "intervals_95": {"home_win": [0.12, 0.20], "draw": [0.08, 0.14], "away_win": [0.69, 0.78]},
            },
        },
    }
    client = _FailingHistoryClient()
    store = _ExistingPredictionStore(fixture, identity_match=True, records=[stored])
    runner = V8DailyRunner(
        config=EngineConfig(), client=client, prediction_store=store
    )
    results = runner._analyze_sport("football", client, now, fixtures=[fixture])[0]
    return results, 1, 0, 0, 1, fixture, client, store


def test_existing_provider_identity_skips_before_team_history_request():
    results, count, blocked, saved, already_recorded = _run_already_saved_fixture(
        identity_match=True
    )
    assert count == 1
    assert blocked == 0
    assert saved == 0
    assert already_recorded == 1
    assert results[0]["decision"] == "TAHMİN ZATEN KAYITLI — GÜNCEL İDDAA ORANI YOK"
    assert results[0]["bet_assessment"]["status"] == "ODDS_REQUIRED"


def test_existing_exact_event_skips_before_team_history_request():
    results, count, blocked, saved, already_recorded = _run_already_saved_fixture(
        identity_match=False
    )
    assert count == 1
    assert blocked == 0
    assert saved == 0
    assert already_recorded == 1
    assert results[0]["decision"] == "TAHMİN ZATEN KAYITLI — GÜNCEL İDDAA ORANI YOK"




def test_existing_prediction_with_fresh_iddaa_price_is_fully_reanalysed():
    now = datetime.now(timezone.utc)

    class GoodHistoryClient:
        def get_team_matches(self, sport, slug, limit):
            target = "Home" if slug == "home" else "Away"
            rows = []
            for index in range(8):
                kickoff = now - timedelta(days=index + 1)
                if target == "Home":
                    home, away = target, f"Opponent {index}"
                    home_score, away_score = 2 + (index % 3), 1 + (index % 2)
                else:
                    home, away = f"Opponent {index}", target
                    home_score, away_score = 1 + (index % 2), 2 + (index % 3)
                rows.append({
                    "status": "finished",
                    "home": {"name": home},
                    "away": {"name": away},
                    "competition": "League",
                    "score": {"home": home_score, "away": away_score},
                    "start_time": kickoff.isoformat(),
                })
            return rows

    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(hours=4),
        "SportScore", "saved-provider-id",
        {
            "home": {"name": "Home", "slug": "home"},
            "away": {"name": "Away", "slug": "away"},
        },
    )
    snapshot = IddaaOddsSnapshot(
        "iddaa.com", now,
        {("football", "sportscore", "saved-provider-id"): {
            "home_win": 1.80, "draw": 3.30, "away_win": 4.20,
            "over_1_5": 1.30, "under_1_5": 3.20,
            "over_2_5": 1.90, "under_2_5": 1.90,
        }},
        source="iddaa.com:sportsbookv2",
        parity_verified=True,
        source_updated_at=now,
        source_timestamp_verified=True,
        source_timestamp_source="HTTP Last-Modified",
    )
    store = _ExistingPredictionStore(fixture, identity_match=True)
    runner = V8DailyRunner(
        config=EngineConfig(
            monte_carlo_runs=20, stress_runs=20, bootstrap_runs=20
        ),
        client=GoodHistoryClient(),
        prediction_store=store,
    )

    results, count, blocked, saved, already_recorded = runner._analyze_sport(
        "football", runner.client, now, odds_snapshot=snapshot, fixtures=[fixture]
    )

    assert count == 1
    assert blocked == 0
    assert saved == 0
    assert already_recorded == 1
    assert results[0]["decision"] == (
        "MEVCUT TAHMİN GÜNCEL VERİ VE ORANLA YENİDEN ANALİZ EDİLDİ"
    )
    assert results[0]["probabilities"]
    assert results[0]["monte_carlo"]["runs"] == 20
    assert results[0]["bet_assessment"]["status"] != "EXISTING_IMMUTABLE_RECORD_NOT_REASSESSED"


def test_bet_opportunity_summary_requires_quality_source_parity_and_positive_ev():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "12345", {},
    )
    assessment = {
        "status": "VALUE_CANDIDATE_REVIEW", "probability_gate": "PASS",
        "probability": 0.72, "decimal_odds": 1.60,
        "expected_value_per_unit": 0.152, "edge": 0.095, "market": "home_win",
    }
    base = {
        "fixture": fixture, "quality": 90, "bet_assessment": assessment,
        "odds_source": "iddaa.com:sportsbookv2", "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
        "odds_quotes": {"home_win": 1.60},
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": now.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "monte_carlo": {"probabilities": {"home_win": 0.72}},
        "stress_test": {"probabilities": {"home_win": 0.71}},
        "bootstrap": {
            "probabilities": {"home_win": 0.72},
            "intervals_95": {"home_win": [0.70, 0.74]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [base], 0.70, 80
    )
    assert statuses == {"VALUE_CANDIDATE_REVIEW": 1}
    assert len(candidates) == 1
    assert candidates[0]["market"] == "home_win"
    assert candidates[0]["monte_carlo_probability"] == 0.72
    assert candidates[0]["stress_test_probability"] == 0.71
    assert candidates[0]["bootstrap_interval_95"] == [0.70, 0.74]

    _, low_quality = V8DailyRunner._build_bet_opportunity_summary(
        [{**base, "quality": 79}], 0.70, 80
    )
    _, non_iddaa = V8DailyRunner._build_bet_opportunity_summary(
        [{**base, "odds_source": "other-bookmaker"}], 0.70, 80
    )
    _, no_parity = V8DailyRunner._build_bet_opportunity_summary(
        [{**base, "odds_parity_verified": False}], 0.70, 80
    )
    assert low_quality == []
    assert non_iddaa == []
    assert no_parity == []

    stale = {
        **base,
        "odds_captured_at": (now - timedelta(minutes=16)).isoformat(),
        "odds_source_updated_at": (now - timedelta(minutes=16)).isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
    }
    source_stale_but_recent_capture = {
        **base,
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": (now - timedelta(minutes=16)).isoformat(),
    }
    source_stale_statuses, source_stale_candidates = V8DailyRunner._build_bet_opportunity_summary(
        [source_stale_but_recent_capture], 0.70, 80, now=now
    )
    assert source_stale_statuses == {"STALE_ODDS": 1}
    assert source_stale_candidates == []

    stale_statuses, stale_candidates = V8DailyRunner._build_bet_opportunity_summary(
        [stale], 0.70, 80, now=now
    )
    assert stale_statuses == {"STALE_ODDS": 1}
    assert stale_candidates == []

    future = {
        **base,
        "odds_captured_at": (now + timedelta(minutes=1)).isoformat(),
        "odds_source_updated_at": (now + timedelta(minutes=1)).isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
    }
    future_statuses, future_candidates = V8DailyRunner._build_bet_opportunity_summary(
        [future], 0.70, 80, now=now
    )
    assert future_statuses == {"STALE_ODDS": 1}
    assert future_candidates == []


def test_value_candidate_requires_positive_stress_and_bootstrap_lower_bound_ev():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "robust-ev-gate", {},
    )
    base = {
        "fixture": fixture,
        "quality": 95,
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.90,
            "decimal_odds": 1.40,
            "expected_value_per_unit": 0.26,
            "edge": 0.1857,
            "market": "home_win",
        },
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
        "odds_quotes": {"home_win": 1.40},
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": now.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "monte_carlo": {"probabilities": {"home_win": 0.90}},
        "stress_test": {"probabilities": {"home_win": 0.75}},
        "bootstrap": {
            "probabilities": {"home_win": 0.90},
            "intervals_95": {"home_win": [0.72, 0.94]},
        },
    }

    stress_failure = {
        **base,
        "stress_test": {"probabilities": {"home_win": 0.71}},
        "bootstrap": {
            "probabilities": {"home_win": 0.90},
            "intervals_95": {"home_win": [0.72, 0.94]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [stress_failure], 0.70, 80, now=now
    )
    assert statuses == {"STRESS_EXPECTED_VALUE_NOT_POSITIVE": 1}
    assert candidates == []

    bootstrap_failure = {
        **base,
        "stress_test": {"probabilities": {"home_win": 0.75}},
        "bootstrap": {
            "probabilities": {"home_win": 0.90},
            "intervals_95": {"home_win": [0.71, 0.94]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [bootstrap_failure], 0.70, 80, now=now
    )
    assert statuses == {"BOOTSTRAP_LOWER_BOUND_EV_NOT_POSITIVE": 1}
    assert candidates == []

    both_fail = {
        **stress_failure,
        "bootstrap": {
            "probabilities": {"home_win": 0.90},
            "intervals_95": {"home_win": [0.71, 0.94]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [both_fail], 0.70, 80, now=now
    )
    assert statuses == {"STRESS_AND_BOOTSTRAP_EV_NOT_POSITIVE": 1}
    assert candidates == []

    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [base], 0.70, 80, now=now
    )
    assert statuses == {"VALUE_CANDIDATE_REVIEW": 1}
    assert len(candidates) == 1
    assert candidates[0]["stress_expected_value_per_unit"] > 0
    assert candidates[0]["bootstrap_lower_expected_value_per_unit"] > 0


def test_value_candidate_requires_positive_ev_for_monte_carlo_too():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "robust-monte-carlo-ev-gate", {},
    )
    item = {
        "fixture": fixture,
        "quality": 95,
        "probabilities": {"home_win": 0.90},
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.90,
            "decimal_odds": 1.40,
            "expected_value_per_unit": 0.26,
            "edge": 0.1857,
            "market": "home_win",
        },
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
        "odds_quotes": {"home_win": 1.40},
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": now.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "monte_carlo": {"probabilities": {"home_win": 0.71}},
        "stress_test": {"probabilities": {"home_win": 0.75}},
        "bootstrap": {
            "probabilities": {"home_win": 0.90},
            "intervals_95": {"home_win": [0.72, 0.94]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [item], 0.70, 80, now=now
    )
    assert statuses == {"ROBUST_SIMULATION_EV_NOT_POSITIVE": 1}
    assert candidates == []


def test_positive_ev_candidate_requires_mbs_one_verified():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "mbs-not-verified", {},
    )
    item = {
        "fixture": fixture,
        "quality": 95,
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.35,
            "edge": 0.10,
            "market": "home_win",
        },
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": False,
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": now.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "odds_quotes": {"home_win": 1.80},
        "monte_carlo": {"probabilities": {"home_win": 0.75}},
        "stress_test": {"probabilities": {"home_win": 0.74}},
        "bootstrap": {
            "probabilities": {"home_win": 0.75},
            "intervals_95": {"home_win": [0.71, 0.78]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [item], 0.70, 80, now=now
    )
    assert statuses == {"MBS_NOT_VERIFIED": 1}
    assert candidates == []


def test_positive_ev_candidate_requires_exact_market_quote_match():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "quote-market-mismatch", {},
    )
    item = {
        "fixture": fixture,
        "quality": 95,
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.35,
            "edge": 0.10,
            "market": "home_win",
        },
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": now.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "odds_quotes": {"away_win": 2.10},
        "monte_carlo": {"probabilities": {"home_win": 0.75}},
        "stress_test": {"probabilities": {"home_win": 0.74}},
        "bootstrap": {
            "probabilities": {"home_win": 0.75},
            "intervals_95": {"home_win": [0.71, 0.78]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [item], 0.70, 80, now=now
    )
    assert statuses == {"ODDS_REQUIRED": 1}
    assert candidates == []


def test_statistical_report_prints_match_result_prediction_separately_from_bet_status():
    now = datetime(2026, 12, 22, 12, tzinfo=timezone.utc)
    fixture = Fixture(
        "football", "Home FC", "Away FC", "League",
        now + timedelta(days=1), "SportScore", "forecast-report-1", {},
    )
    item = {
        "fixture": fixture,
        "decision": "TAHMİN KAYDEDİLDİ",
        "quality": 95,
        "probabilities": {"home_win": 0.18, "draw": 0.22, "away_win": 0.60},
        "monte_carlo": {"probabilities": {"home_win": 0.19, "draw": 0.22, "away_win": 0.59}},
        "stress_test": {"probabilities": {"home_win": 0.21, "draw": 0.23, "away_win": 0.56}},
        "bootstrap": {
            "probabilities": {"home_win": 0.18, "draw": 0.22, "away_win": 0.60},
            "intervals_95": {"home_win": [0.14, 0.22], "draw": [0.18, 0.26], "away_win": [0.55, 0.65]},
        },
        "bet_assessment": {"status": "ODDS_REQUIRED"},
    }
    report = V8DailyRunner._statistical_report(
        [item], [], now.isoformat(),
        bet_status_counts={"ODDS_REQUIRED": 1},
        bet_candidates=[],
    )
    assert "MAÇ SONUCU TAHMİNLERİ (1X2" in report
    assert "Away FC kazanır" in report
    assert "model=60.0%" in report
    assert "MODEL_70_ESIGI_ALTINDA" in report
    assert "Oynanabilir bahis adayı kontrolü" in report
    assert "bahis önermiyor" in report


def test_statistical_report_marks_result_confidence_only_when_all_simulations_and_interval_pass():
    now = datetime(2026, 12, 22, 12, tzinfo=timezone.utc)
    fixture = Fixture(
        "football", "Home FC", "Away FC", "League",
        now + timedelta(days=1), "SportScore", "forecast-report-2", {},
    )
    item = {
        "fixture": fixture,
        "decision": "TAHMİN KAYDEDİLDİ",
        "quality": 96,
        "probabilities": {"home_win": 0.73, "draw": 0.12, "away_win": 0.15},
        "monte_carlo": {"probabilities": {"home_win": 0.74}},
        "stress_test": {"probabilities": {"home_win": 0.72}},
        "bootstrap": {
            "probabilities": {"home_win": 0.75},
            "intervals_95": {"home_win": [0.70, 0.80]},
        },
    }
    report = V8DailyRunner._statistical_report([item], [], now.isoformat())
    assert "Home FC kazanır" in report
    assert "MODEL_VE_SIMULASYON_70_ESIGINI_GECTI" in report


def test_statistical_report_shows_explicit_no_bet_when_no_candidate():
    report = V8DailyRunner._statistical_report(
        [], [], "2026-12-21T12:00:00+00:00",
        bet_status_counts={"ODDS_REQUIRED": 3},
        bet_candidates=[],
    )
    assert "Oynanabilir bahis adayı kontrolü" in report
    assert "ODDS_REQUIRED: 3" in report
    assert "bahis önermiyor" in report


def test_statistical_report_displays_candidate_odds_expiry():
    report = V8DailyRunner._statistical_report(
        [], [], "2026-12-22T12:00:00+00:00",
        bet_status_counts={"VALUE_CANDIDATE_REVIEW": 1},
        bet_candidates=[{
            "sport": "football",
            "home": "Home",
            "away": "Away",
            "market": "home_win",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.35,
            "mbs": 1,
            "data_quality": 95,
            "kickoff": "2026-12-23T12:00:00+00:00",
            "odds_captured_at": "2026-12-22T11:55:00+00:00",
            "odds_source_updated_at": "2026-12-22T11:55:00+00:00",
            "odds_source_timestamp_verified": True,
            "odds_source_timestamp_source": "HTTP Last-Modified",
            "odds_valid_until": "2026-12-22T12:10:00+00:00",
        }],
    )
    assert "oran yakalama=2026-12-22T11:55:00+00:00" in report
    assert "son geçerlilik=2026-12-22T12:10:00+00:00" in report


def test_detailed_match_report_hides_stale_odds_and_marks_non_candidate():
    now = datetime(2026, 12, 22, 17, 0, tzinfo=timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League",
        now + timedelta(hours=3), "SportScore", "stale-detail-1", {},
    )
    item = {
        "fixture": fixture,
        "decision": "MEVCUT TAHMİN GÜNCEL VERİ VE ORANLA YENİDEN ANALİZ EDİLDİ",
        "quality": 95,
        "probabilities": {"home_win": 0.75},
        "odds_quotes": {"home_win": 1.80},
        "odds_captured_at": (now - timedelta(minutes=16)).isoformat(),
        "odds_source_updated_at": (now - timedelta(minutes=16)).isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "odds_mbs_one_verified": True,
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "market": "home_win",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.35,
        },
    }
    report = V8DailyRunner._statistical_report([item], [], now.isoformat())
    assert "STALE_ODDS" in report
    assert "GÖSTERİLMİYOR" in report
    assert "EV=0.35" not in report
    assert "Kaynak oranları: {'home_win': 1.8}" not in report


def test_detailed_match_report_shows_fresh_odds_expiry():
    now = datetime(2026, 12, 22, 17, 0, tzinfo=timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League",
        now + timedelta(hours=3), "SportScore", "fresh-detail-1", {},
    )
    item = {
        "fixture": fixture,
        "decision": "TAHMİN KAYDEDİLDİ",
        "quality": 95,
        "odds_quotes": {"home_win": 1.80},
        "odds_mbs_one_verified": True,
        "odds_captured_at": (now - timedelta(minutes=5)).isoformat(),
        "odds_source_updated_at": (now - timedelta(minutes=5)).isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "bet_assessment": {
            "status": "NO_POSITIVE_EXPECTED_VALUE",
            "market": "home_win",
            "probability": 0.65,
            "decimal_odds": 1.80,
            "expected_value_per_unit": -0.17,
        },
    }
    report = V8DailyRunner._statistical_report([item], [], now.isoformat())
    assert "Kaynak oranları: {'home_win': 1.8}" in report
    assert "Oran geçerlilik üst sınırı: 2026-12-22T17:10:00+00:00" in report


def test_detailed_match_report_never_shows_ev_without_matching_quote():
    now = datetime(2026, 12, 22, 17, 0, tzinfo=timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League",
        now + timedelta(hours=3), "SportScore", "missing-selected-quote", {},
    )
    item = {
        "fixture": fixture,
        "decision": "TAHMİN KAYDEDİLDİ",
        "quality": 95,
        "odds_quotes": {"away_win": 2.10},
        "odds_mbs_one_verified": True,
        "odds_captured_at": (now - timedelta(minutes=5)).isoformat(),
        "odds_source_updated_at": (now - timedelta(minutes=5)).isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "market": "home_win",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.35,
        },
    }
    report = V8DailyRunner._statistical_report([item], [], now.isoformat())
    assert "ODDS_REQUIRED" in report
    assert "EV=0.35" not in report


def test_detailed_match_report_hides_price_without_mbs_verification():
    now = datetime(2026, 12, 22, 17, 0, tzinfo=timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League",
        now + timedelta(hours=3), "SportScore", "no-mbs-verified", {},
    )
    item = {
        "fixture": fixture,
        "decision": "TAHMİN KAYDEDİLDİ",
        "quality": 95,
        "odds_quotes": {"home_win": 1.80},
        "odds_mbs_one_verified": False,
        "odds_captured_at": (now - timedelta(minutes=5)).isoformat(),
        "odds_source_updated_at": (now - timedelta(minutes=5)).isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "market": "home_win",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.35,
        },
    }
    report = V8DailyRunner._statistical_report([item], [], now.isoformat())
    assert "MBS_NOT_VERIFIED" in report
    assert "EV=0.35" not in report
    assert "Kaynak oranları: {'home_win': 1.8}" not in report


def test_candidate_is_rejected_if_kickoff_passes_before_report_generation():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now - timedelta(seconds=1),
        "SportScore", "kickoff-passed-at-report", {},
    )
    item = {
        "fixture": fixture,
        "quality": 95,
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.35,
            "edge": 0.10,
            "market": "home_win",
        },
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": now.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "odds_quotes": {"home_win": 1.80},
        "monte_carlo": {"probabilities": {"home_win": 0.75}},
        "stress_test": {"probabilities": {"home_win": 0.74}},
        "bootstrap": {
            "probabilities": {"home_win": 0.75},
            "intervals_95": {"home_win": [0.71, 0.78]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [item], 0.70, 80, now=now
    )
    assert statuses == {"KICKOFF_PASSED": 1}
    assert candidates == []


def test_stale_prices_are_not_counted_as_current_non_candidate_assessments():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "stale-non-candidate-1", {},
    )
    stale_capture = (now - timedelta(minutes=16)).isoformat()
    for status in ("NO_POSITIVE_EXPECTED_VALUE", "BELOW_MINIMUM_CONFIDENCE", "ODDS_REQUIRED"):
        item = {
            "fixture": fixture,
            "quality": 90,
            "odds_source": "iddaa.com:sportsbookv2",
            "odds_parity_verified": True,
            "odds_mbs_one_verified": True,
            "odds_captured_at": stale_capture,
            "odds_source_updated_at": stale_capture,
            "odds_source_timestamp_verified": True,
            "odds_source_timestamp_source": "HTTP Last-Modified",
            "odds_quotes": {"home_win": 1.80},
            "bet_assessment": {
                "status": status,
                "probability_gate": "PASS",
                "probability": 0.72,
                "decimal_odds": 1.80,
                "expected_value_per_unit": -0.10,
                "edge": 0.10,
                "market": "home_win",
            },
        }
        statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
            [item], 0.70, 80, now=now
        )
        assert statuses == {"STALE_ODDS": 1}
        assert candidates == []


def test_priced_candidate_without_verified_source_timestamp_is_fail_closed():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "missing-capture-1", {},
    )
    item = {
        "fixture": fixture,
        "quality": 90,
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_quotes": {"home_win": 1.80},
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.72,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.10,
            "edge": 0.10,
            "market": "home_win",
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [item], 0.70, 80, now=now
    )
    assert statuses == {"ODDS_SOURCE_FRESHNESS_UNVERIFIED": 1}
    assert candidates == []


def test_priced_candidate_with_verified_http_capture_can_pass_freshness_gate():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "capture-proof-1", {},
    )
    item = {
        "fixture": fixture,
        "quality": 90,
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_quotes": {"home_win": 1.60},
        "odds_captured_at": now.isoformat(),
        "odds_source_timestamp_verified": False,
        "odds_response_capture_verified": True,
        "odds_mbs_one_verified": True,
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.72,
            "decimal_odds": 1.60,
            "expected_value_per_unit": 0.152,
            "edge": 0.095,
            "market": "home_win",
        },
        "monte_carlo": {"probabilities": {"home_win": 0.72}},
        "stress_test": {"probabilities": {"home_win": 0.71}},
        "bootstrap": {
            "probabilities": {"home_win": 0.72},
            "intervals_95": {"home_win": [0.70, 0.74]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [item], 0.70, 75, now=now
    )
    assert statuses == {"VALUE_CANDIDATE_REVIEW": 1}
    assert len(candidates) == 1
    assert candidates[0]["odds_response_capture_verified"] is True
    assert candidates[0]["odds_source_timestamp_verified"] is False


def test_fixture_starting_during_history_fetch_is_skipped_before_simulation(tmp_path):
    from scripts.engine.storage.predictions import PredictionStore

    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(minutes=5),
        "SportScore", "kickoff-crossed-during-history",
        {
            "home": {"name": "Home", "slug": "home"},
            "away": {"name": "Away", "slug": "away"},
        },
    )

    class GoodHistoryClient:
        def get_team_matches(self, sport, slug, limit):
            target = "Home" if slug == "home" else "Away"
            rows = []
            for index in range(8):
                if target == "Home":
                    home, away = "Home", f"Opponent {index}"
                    home_score, away_score = 2 + (index % 3), 1 + (index % 2)
                else:
                    home, away = f"Opponent {index}", "Away"
                    home_score, away_score = 1 + (index % 2), 2 + (index % 3)
                rows.append({
                    "status": "finished",
                    "home": {"name": home},
                    "away": {"name": away},
                    "competition": "League",
                    "score": {"home": home_score, "away": away_score},
                    "start_time": (now - timedelta(days=index + 1)).isoformat(),
                })
            return rows

    clock_values = iter([now, now + timedelta(minutes=6)])
    runner = V8DailyRunner(
        config=EngineConfig(monte_carlo_runs=20, stress_runs=20, bootstrap_runs=20),
        client=GoodHistoryClient(),
        prediction_store=PredictionStore(tmp_path / "predictions.jsonl"),
    )
    results, count, blocked, saved, already_recorded = runner._analyze_sport(
        "football",
        runner.client,
        now,
        fixtures=[fixture],
        clock=lambda: next(clock_values),
    )
    assert count == 1
    assert blocked == 0
    assert saved == 0
    assert already_recorded == 0
    assert results[0]["skip_reason"] == "KICKOFF_PASSED_DURING_HISTORY_FETCH"
    assert "monte_carlo" not in results[0]


def test_odds_expiring_during_simulation_are_not_used_for_assessment():
    now = datetime.now(timezone.utc)

    class GoodHistoryClient:
        def get_team_matches(self, sport, slug, limit):
            target = "Home" if slug == "home" else "Away"
            rows = []
            for index in range(8):
                kickoff = now - timedelta(days=index + 1)
                if target == "Home":
                    home, away = "Home", f"Opponent {index}"
                    home_score, away_score = 2 + (index % 3), 1 + (index % 2)
                else:
                    home, away = f"Opponent {index}", "Away"
                    home_score, away_score = 1 + (index % 2), 2 + (index % 3)
                rows.append({
                    "status": "finished",
                    "home": {"name": home},
                    "away": {"name": away},
                    "competition": "League",
                    "score": {"home": home_score, "away": away_score},
                    "start_time": kickoff.isoformat(),
                })
            return rows

    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(hours=4),
        "SportScore", "saved-provider-id",
        {
            "home": {"name": "Home", "slug": "home"},
            "away": {"name": "Away", "slug": "away"},
        },
    )
    snapshot = IddaaOddsSnapshot(
        "iddaa.com", now,
        {("football", "sportscore", "saved-provider-id"): {
            "home_win": 1.80, "draw": 3.30, "away_win": 4.20,
        }},
        source="iddaa.com:sportsbookv2",
        parity_verified=True,
        source_updated_at=now,
        source_timestamp_verified=True,
        source_timestamp_source="HTTP Last-Modified",
    )
    clock_values = iter([
        now,
        now,
        now + timedelta(minutes=16),
    ])
    runner = V8DailyRunner(
        config=EngineConfig(
            monte_carlo_runs=20, stress_runs=20, bootstrap_runs=20
        ),
        client=GoodHistoryClient(),
        prediction_store=_ExistingPredictionStore(fixture, identity_match=True),
    )
    results, count, blocked, saved, already_recorded = runner._analyze_sport(
        "football",
        runner.client,
        now,
        odds_snapshot=snapshot,
        fixtures=[fixture],
        clock=lambda: next(clock_values),
    )
    assert count == 1
    assert blocked == 0
    assert saved == 0
    assert already_recorded == 1
    assert results[0]["bet_assessment"]["status"] == "ODDS_REQUIRED"
    assert results[0]["odds_quotes"] is None
    assert results[0]["odds_captured_at"] is None


def test_positive_ev_candidate_requires_all_simulation_evidence():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "missing-simulation-evidence", {},
    )
    item = {
        "fixture": fixture,
        "quality": 95,
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.35,
            "edge": 0.10,
            "market": "home_win",
        },
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": now.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "odds_quotes": {"home_win": 1.80},
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [item], 0.70, 80, now=now
    )
    assert statuses == {"SIMULATION_DATA_REQUIRED": 1}
    assert candidates == []


def test_candidate_requires_simulation_points_and_bootstrap_lower_bound_at_least_70_percent():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "wide-bootstrap-interval", {},
    )
    base = {
        "fixture": fixture,
        "quality": 95,
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.745,
            "decimal_odds": 1.35,
            "expected_value_per_unit": 0.006,
            "edge": 0.01,
            "market": "btts_yes",
        },
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": now.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "odds_quotes": {"btts_yes": 1.35},
        "monte_carlo": {"probabilities": {"btts_yes": 0.745}},
        "stress_test": {"probabilities": {"btts_yes": 0.742}},
        "bootstrap": {
            "probabilities": {"btts_yes": 0.738},
            "intervals_95": {"btts_yes": [0.653, 0.812]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [base], 0.70, 80, now=now
    )
    assert statuses == {"SIMULATION_CONFIDENCE_BELOW_MINIMUM": 1}
    assert candidates == []

    low_stress = {
        **base,
        "stress_test": {"probabilities": {"btts_yes": 0.699}},
        "bootstrap": {
            "probabilities": {"btts_yes": 0.72},
            "intervals_95": {"btts_yes": [0.70, 0.78]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [low_stress], 0.70, 80, now=now
    )
    assert statuses == {"SIMULATION_CONFIDENCE_BELOW_MINIMUM": 1}
    assert candidates == []


def test_candidate_ranking_prioritizes_probability_before_expected_value():
    now = datetime.now(timezone.utc)
    high_probability_fixture = Fixture(
        "football", "Safer Home", "Safer Away", "League",
        now + timedelta(days=1), "SportScore", "higher-probability", {},
    )
    lower_probability_fixture = Fixture(
        "football", "Value Home", "Value Away", "League",
        now + timedelta(days=1), "SportScore", "higher-ev", {},
    )
    def make_item(fixture, probability, expected_value, mbs=1):
        return {
            "fixture": fixture,
            "quality": 95,
            "bet_assessment": {
                "status": "VALUE_CANDIDATE_REVIEW",
                "probability_gate": "PASS",
                "probability": probability,
                "decimal_odds": 1.80,
                "expected_value_per_unit": expected_value,
                "edge": expected_value,
                "market": "home_win",
            },
            "odds_source": "iddaa.com:sportsbookv2",
            "odds_parity_verified": True,
            "odds_mbs_one_verified": mbs == 1,
            "odds_mbs_verified": True,
            "odds_mbs": mbs,
            "odds_captured_at": now.isoformat(),
            "odds_source_updated_at": now.isoformat(),
            "odds_source_timestamp_verified": True,
            "odds_source_timestamp_source": "HTTP Last-Modified",
            "odds_quotes": {"home_win": 1.80},
            "monte_carlo": {"probabilities": {"home_win": probability - 0.01}},
            "stress_test": {"probabilities": {"home_win": probability - 0.03}},
            "bootstrap": {
                "probabilities": {"home_win": probability - 0.01},
                "intervals_95": {
                    "home_win": [probability - 0.04, probability + 0.02]
                },
            },
        }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [
            make_item(lower_probability_fixture, 0.74, 0.40, mbs=2),
            make_item(high_probability_fixture, 0.82, 0.10, mbs=1),
        ],
        0.70,
        80,
        now=now,
    )
    assert statuses == {"VALUE_CANDIDATE_REVIEW": 2}
    assert candidates[0]["home"] == "Safer Home"
    assert candidates[0]["probability"] == 0.82
    mbs_two_candidate = next(candidate for candidate in candidates if candidate["mbs"] == 2)
    assert mbs_two_candidate["coupon_minimum_matches"] == 2
    assert mbs_two_candidate["single_match_eligible"] is False


def test_value_candidate_without_any_price_snapshot_is_rejected_cleanly():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "candidate-without-any-odds", {},
    )
    item = {
        "fixture": fixture,
        "quality": 95,
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "expected_value_per_unit": 0.35,
            "edge": 0.10,
            "market": "home_win",
        },
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
        "monte_carlo": {"probabilities": {"home_win": 0.75}},
        "stress_test": {"probabilities": {"home_win": 0.74}},
        "bootstrap": {
            "probabilities": {"home_win": 0.75},
            "intervals_95": {"home_win": [0.71, 0.78]},
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [item], 0.70, 80, now=now
    )
    assert statuses == {"STALE_ODDS": 1}
    assert candidates == []


def test_fixture_starting_during_simulation_is_never_saved_as_pre_match(tmp_path):
    from scripts.engine.storage.predictions import PredictionStore

    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(minutes=5),
        "SportScore", "kickoff-crossed-during-simulation",
        {
            "home": {"name": "Home", "slug": "home"},
            "away": {"name": "Away", "slug": "away"},
        },
    )

    class GoodHistoryClient:
        def get_team_matches(self, sport, slug, limit):
            target = "Home" if slug == "home" else "Away"
            rows = []
            for index in range(8):
                if target == "Home":
                    home, away = "Home", f"Opponent {index}"
                    home_score, away_score = 2 + (index % 3), 1 + (index % 2)
                else:
                    home, away = f"Opponent {index}", "Away"
                    home_score, away_score = 1 + (index % 2), 2 + (index % 3)
                rows.append({
                    "status": "finished",
                    "home": {"name": home},
                    "away": {"name": away},
                    "competition": "League",
                    "score": {"home": home_score, "away": away_score},
                    "start_time": (now - timedelta(days=index + 1)).isoformat(),
                })
            return rows

    clock_values = iter([
        now,
        now,
        now + timedelta(minutes=6),
    ])
    store = PredictionStore(tmp_path / "predictions-kickoff-sim.jsonl")
    runner = V8DailyRunner(
        config=EngineConfig(monte_carlo_runs=20, stress_runs=20, bootstrap_runs=20),
        client=GoodHistoryClient(),
        prediction_store=store,
    )
    results, count, blocked, saved, already_recorded = runner._analyze_sport(
        "football",
        runner.client,
        now,
        fixtures=[fixture],
        clock=lambda: next(clock_values),
    )
    assert count == 1
    assert blocked == 0
    assert saved == 0
    assert already_recorded == 0
    assert results[0]["skip_reason"] == "KICKOFF_PASSED_DURING_SIMULATION"
    assert store.existing_prediction_keys() == (set(), set())


def test_candidate_selection_checks_all_markets_before_rejecting_fixture():
    now = datetime.now(timezone.utc)
    fixture = Fixture(
        "football", "Home", "Away", "League", now + timedelta(days=1),
        "SportScore", "alternate-market-robustness", {},
    )
    item = {
        "fixture": fixture,
        "quality": 95,
        "probabilities": {"home_win": 0.76, "double_chance_1x": 0.82},
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "probability": 0.76,
            "decimal_odds": 1.60,
            "expected_value_per_unit": 0.216,
            "edge": 0.135,
            "market": "home_win",
        },
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
        "odds_captured_at": now.isoformat(),
        "odds_source_updated_at": now.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "odds_quotes": {"home_win": 1.60, "double_chance_1x": 1.25},
        "monte_carlo": {"probabilities": {"home_win": 0.74, "double_chance_1x": 0.84}},
        "stress_test": {"probabilities": {"home_win": 0.69, "double_chance_1x": 0.81}},
        "bootstrap": {
            "probabilities": {"home_win": 0.75, "double_chance_1x": 0.83},
            "intervals_95": {
                "home_win": [0.72, 0.78],
                "double_chance_1x": [0.81, 0.86],
            },
        },
    }
    statuses, candidates = V8DailyRunner._build_bet_opportunity_summary(
        [item], 0.70, 80, now=now
    )
    assert statuses == {"VALUE_CANDIDATE_REVIEW": 1}
    assert len(candidates) == 1
    assert candidates[0]["market"] == "double_chance_1x"
    assert candidates[0]["ensemble_floor"] == 0.81
    assert candidates[0]["probability"] == 0.82

def test_fixture_simulation_seed_is_stable_but_independent_per_match():
    first = fixture_simulation_seed(731, "sportscore:football:match-a", FootballPredictionModel.VERSION)
    repeated = fixture_simulation_seed(731, "sportscore:football:match-a", FootballPredictionModel.VERSION)
    second = fixture_simulation_seed(731, "sportscore:football:match-b", FootballPredictionModel.VERSION)
    changed_model = fixture_simulation_seed(731, "sportscore:football:match-a", "football-poisson-2.0")
    changed_base = fixture_simulation_seed(732, "sportscore:football:match-a", FootballPredictionModel.VERSION)

    assert first == repeated
    assert first != second
    assert first != changed_model
    assert first != changed_base
    assert first >= 0



def test_basketball_history_derives_weighted_form_and_home_away_splits():
    rows = [
        {"status": "finished", "home": {"name": "Hoops"}, "away": {"name": "A"},
         "score": {"home": 90, "away": 85}, "start_time": "2026-12-01T12:00:00Z"},
        {"status": "finished", "home": {"name": "B"}, "away": {"name": "Hoops"},
         "score": {"home": 88, "away": 92}, "start_time": "2026-12-03T12:00:00Z"},
        {"status": "finished", "home": {"name": "Hoops"}, "away": {"name": "C"},
         "score": {"home": 95, "away": 90}, "start_time": "2026-12-05T12:00:00Z"},
        {"status": "finished", "home": {"name": "D"}, "away": {"name": "Hoops"},
         "score": {"home": 89, "away": 96}, "start_time": "2026-12-07T12:00:00Z"},
        {"status": "finished", "home": {"name": "Hoops"}, "away": {"name": "E"},
         "score": {"home": 110, "away": 91}, "start_time": "2026-12-09T12:00:00Z"},
    ]
    summary, scored, conceded = summarize_team_history(
        rows, "Hoops", as_of=datetime(2026, 12, 10, tzinfo=timezone.utc)
    )
    assert summary.matches == 5
    assert summary.home_matches == 3
    assert summary.away_matches == 2
    assert summary.home_scored_mean == (90 + 95 + 110) / 3
    assert summary.away_scored_mean == (92 + 96) / 2
    assert summary.weighted_scored_mean > summary.scored_mean
    assert summary.home_win_rate == 1.0
    assert summary.away_win_rate == 1.0
    assert len(scored) == len(conceded) == 5

def test_full_depth_simulation_is_reserved_for_fresh_exact_odds():
    config = EngineConfig()
    assert simulation_run_counts(config, has_fresh_exact_odds=True) == (
        500_000, 250_000, 50_000, "FULL_DEPTH_FRESH_ODDS"
    )
    assert simulation_run_counts(config, has_fresh_exact_odds=False) == (
        50_000, 25_000, 5_000, "SCREENING_NO_FRESH_ODDS"
    )


def test_screening_simulation_environment_overrides_are_bounded(monkeypatch):
    monkeypatch.setenv("ENGINE_SCREENING_MONTE_CARLO_RUNS", "25000")
    monkeypatch.setenv("ENGINE_SCREENING_STRESS_RUNS", "12000")
    monkeypatch.setenv("ENGINE_SCREENING_BOOTSTRAP_RUNS", "3000")
    config = EngineConfig.from_env()
    assert config.screening_monte_carlo_runs == 25_000
    assert config.screening_stress_runs == 12_000
    assert config.screening_bootstrap_runs == 3_000


def test_screening_simulation_counts_cannot_exceed_full_depth(monkeypatch):
    monkeypatch.setenv("ENGINE_SCREENING_MONTE_CARLO_RUNS", "500001")
    try:
        EngineConfig.from_env()
    except Exception as exc:
        assert "en fazla" in str(exc)
    else:
        raise AssertionError("screening Monte Carlo budget above full depth must fail closed")

