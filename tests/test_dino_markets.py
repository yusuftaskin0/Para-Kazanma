"""Unit tests for the iddaa_tr-to-SportScore odds adapter."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import os
from unittest.mock import patch

from scripts.engine.config import EngineConfig
from scripts.engine.data.dino_markets import DinoIddaaOddsProvider, DinoMarketsClient
from scripts.engine.errors import ConfigurationError, DataSourceError
from scripts.engine.schemas import Fixture


class FakeDinoClient:
    def __init__(self, events=None, *, leagues=None, books=None, as_of=None):
        self.events = list(events or [])
        self.leagues = list(leagues or [{
            "league": "epl", "sport": "soccer",
            "name": "Premier League", "kind": "game",
        }])
        self.books = list(books or [{"key": "iddaa_tr", "name": "Iddaa"}])
        self.as_of = as_of or datetime(2026, 12, 21, 10, 0, tzinfo=timezone.utc).isoformat()
        self.calls = []

    def list_books(self):
        return self.books

    def list_leagues(self):
        return self.leagues

    def get_odds(self, league, **kwargs):
        self.calls.append((league, kwargs))
        return {"as_of": self.as_of, "events": self.events, "next_cursor": None}


class TestDinoOdds:
    def setup_method(self):
        self.now = datetime(2026, 12, 21, 10, 0, tzinfo=timezone.utc)
        self.fixture = Fixture(
            "football", "Home FC", "Away FC", "Premier League",
            self.now + timedelta(hours=3), "SportScore", "ss-match-100",
        )

    def provider(self, client, **kwargs):
        kwargs.setdefault("clock", lambda: self.now)
        return DinoIddaaOddsProvider(client, **kwargs)

    def market(self, key, *, line=None, outcomes=None, updated_at=None):
        row = {
            "key": key, "period": "game", "main": True, "paused": False,
            "updated_at": (updated_at or self.now - timedelta(minutes=2)).isoformat(),
            "outcomes": outcomes or [],
        }
        if line is not None:
            row["line"] = str(line)
        return row

    def event(self, *, home="Home FC", away="Away FC", kickoff=None, books=None):
        return {
            "id": "0123456789abcdef0123456789abcdef",
            "kind": "game", "sport": "soccer", "league": "epl",
            "start_time": (kickoff or self.fixture.kickoff).isoformat(),
            "live": False, "status": "scheduled",
            "home": {"name": home}, "away": {"name": away},
            "books": books if books is not None else [{
                "key": "iddaa_tr",
                "markets": [
                    self.market("moneyline_3way", outcomes=[
                        {"side": "home", "price": "1.75"},
                        {"side": "draw", "price": "3.40"},
                        {"side": "away", "price": "4.80"},
                    ]),
                    self.market("total", line="2.5", outcomes=[
                        {"side": "over", "price": "1.95"},
                        {"side": "under", "price": "1.88"},
                    ]),
                ],
            }],
        }

    def test_maps_exact_soccer_moneyline_and_total_to_sportscore_identity(self):
        client = FakeDinoClient([self.event()], as_of=self.now.isoformat())
        snapshot, stats = self.provider(client).fetch_for_fixtures(
            [self.fixture], now=self.now
        )
        assert snapshot.lookup(self.fixture) == {
            "home_win": 1.75, "draw": 3.40, "away_win": 4.80,
            "over_2_5": 1.95, "under_2_5": 1.88,
        }
        assert stats["fixtures_priced"] == 1
        assert stats["events_matched"] == 1
        assert snapshot.source == "dino.markets:iddaa_tr"
        assert snapshot.parity_verified is False
        # The adapter passes market filters to the client. The client itself
        # injects books=iddaa_tr into the actual HTTP query (tested below).
        assert client.calls[0][1]["markets"] == "moneyline_3way,total"

    def test_as_of_uses_response_time_not_run_start_time(self):
        response_time = self.now + timedelta(minutes=10)
        event = self.event()
        for market in event["books"][0]["markets"]:
            market["updated_at"] = (
                response_time - timedelta(minutes=2)
            ).isoformat()
        client = FakeDinoClient([event], as_of=response_time.isoformat())
        provider = self.provider(client, clock=lambda: response_time)

        snapshot, stats = provider.fetch_for_fixtures(
            [self.fixture], now=self.now
        )

        assert snapshot.lookup(self.fixture) is not None
        assert snapshot.captured_at == response_time
        assert stats["fixtures_priced"] == 1

    def test_stale_as_of_is_rejected_at_response_time(self):
        response_time = self.now + timedelta(minutes=10)
        stale_as_of = response_time - timedelta(minutes=16)
        client = FakeDinoClient([self.event()], as_of=stale_as_of.isoformat())
        provider = self.provider(client, clock=lambda: response_time)

        try:
            provider.fetch_for_fixtures([self.fixture], now=self.now)
        except DataSourceError as exc:
            assert "as_of" in str(exc)
            assert "960s" in str(exc)
        else:
            raise AssertionError("16 dakikalık Dino yanıtı reddedilmeliydi")

    def test_default_market_freshness_limit_is_fifteen_minutes(self):
        assert DinoIddaaOddsProvider.DEFAULT_MAX_MARKET_AGE == timedelta(minutes=15)

    def test_fuzzy_team_name_match_is_never_used(self):
        event = self.event(home="Home F.C.")
        snapshot, stats = self.provider(
            FakeDinoClient([event], as_of=self.now.isoformat())
        ).fetch_for_fixtures([self.fixture], now=self.now)
        assert snapshot.lookup(self.fixture) is None
        assert stats["fixtures_priced"] == 0

    def test_kickoff_must_be_within_sixty_seconds(self):
        event = self.event(kickoff=self.fixture.kickoff + timedelta(seconds=61))
        snapshot, _ = self.provider(
            FakeDinoClient([event], as_of=self.now.isoformat())
        ).fetch_for_fixtures([self.fixture], now=self.now)
        assert snapshot.lookup(self.fixture) is None

    def test_wrong_book_is_never_used(self):
        other_book = [{
            "key": "other_book", "markets": self.event()["books"][0]["markets"]
        }]
        event = self.event(books=other_book)
        snapshot, _ = self.provider(
            FakeDinoClient([event], as_of=self.now.isoformat())
        ).fetch_for_fixtures([self.fixture], now=self.now)
        assert snapshot.lookup(self.fixture) is None

    def test_stale_market_is_skipped(self):
        old = self.market(
            "moneyline_3way",
            outcomes=[
                {"side": "home", "price": "1.75"},
                {"side": "draw", "price": "3.40"},
                {"side": "away", "price": "4.80"},
            ],
            updated_at=self.now - timedelta(minutes=16),
        )
        event = self.event(books=[{"key": "iddaa_tr", "markets": [old]}])
        snapshot, stats = self.provider(
            FakeDinoClient([event], as_of=self.now.isoformat())
        ).fetch_for_fixtures([self.fixture], now=self.now)
        assert snapshot.lookup(self.fixture) is None
        assert stats["stale_markets_skipped"] == 1

    def test_duplicate_event_mapping_is_marked_ambiguous(self):
        event = self.event()
        snapshot, stats = self.provider(
            FakeDinoClient([event, dict(event)], as_of=self.now.isoformat())
        ).fetch_for_fixtures([self.fixture], now=self.now)
        assert snapshot.lookup(self.fixture) is None
        assert stats["ambiguous_events_skipped"] >= 1

    def test_unmapped_competition_is_not_guessed(self):
        fixture = Fixture(
            "football", "Home FC", "Away FC", "Unknown Cup",
            self.fixture.kickoff, "SportScore", "ss-unknown",
        )
        client = FakeDinoClient([self.event()], as_of=self.now.isoformat())
        snapshot, stats = self.provider(client).fetch_for_fixtures(
            [fixture], now=self.now
        )
        assert snapshot.lookup(fixture) is None
        assert client.calls == []
        assert stats["unmapped_competitions"] == ["football:Unknown Cup"]

    def test_exact_match_diagnostics_explain_team_and_kickoff_mismatches(self):
        wrong_team = self.event(home="Different Home")
        wrong_kickoff = self.event(kickoff=self.fixture.kickoff + timedelta(seconds=61))
        client = FakeDinoClient(
            [wrong_team, wrong_kickoff], as_of=self.now.isoformat()
        )
        snapshot, stats = self.provider(client).fetch_for_fixtures(
            [self.fixture], now=self.now
        )
        assert snapshot.lookup(self.fixture) is None
        assert stats["events_examined"] == 2
        assert stats["event_team_name_mismatch_skipped"] == 1
        assert stats["event_kickoff_mismatch_skipped"] == 1
        assert stats["events_identity_matched"] == 0

    def test_catalog_verified_default_league_aliases_resolve_exact_codes(self):
        catalog = [
            {"league": "saudi_arabia_first_division", "sport": "soccer", "name": "First Division - Saudi Arabia", "kind": "game"},
            {"league": "oman_professional_league", "sport": "soccer", "name": "Professional League - Oman", "kind": "game"},
            {"league": "tanzania_premier_league", "sport": "soccer", "name": "Premier League - Tanzania", "kind": "game"},
            {"league": "kenya_premier_league", "sport": "soccer", "name": "Premier League - Kenya", "kind": "game"},
        ]
        client = FakeDinoClient(leagues=catalog, as_of=self.now.isoformat())
        provider = self.provider(client)
        expected = (
            ("Saudi Arabia Division 1", "saudi_arabia_first_division"),
            ("Oman Professional League", "oman_professional_league"),
            ("Tanzanian Premier League", "tanzania_premier_league"),
            ("Kenyan Premier League", "kenya_premier_league"),
        )
        for index, (competition, league_code) in enumerate(expected):
            fixture = Fixture(
                "football", f"Home {index}", f"Away {index}", competition,
                self.fixture.kickoff, "SportScore", f"alias-{index}",
            )
            snapshot, stats = provider.fetch_for_fixtures([fixture], now=self.now)
            assert snapshot.lookup(fixture) is None
            assert client.calls[-1][0] == league_code
            assert stats["mapped_competition_count"] == 1
            assert stats["unmapped_competition_count"] == 0

    def test_unavailable_leagues_are_not_mapped_to_nearby_catalogue_entries(self):
        unsupported = (
            "Ethiopia Premier League",
            "Ethiopian Higher League",
            "SAR L",
            "UAE U19 Cup",
        )
        client = FakeDinoClient(as_of=self.now.isoformat())
        provider = self.provider(client)
        for index, competition in enumerate(unsupported):
            fixture = Fixture(
                "football", f"Home {index}", f"Away {index}", competition,
                self.fixture.kickoff, "SportScore", f"unsupported-{index}",
            )
            snapshot, stats = provider.fetch_for_fixtures([fixture], now=self.now)
            assert snapshot.lookup(fixture) is None
            assert client.calls == []
            assert stats["unmapped_competitions"] == [f"football:{competition}"]

    def test_iddaa_nba_competition_resolves_only_to_unique_live_nba_catalogue_slug(self):
        fixture = Fixture(
            "basketball", "Milwaukee", "Minnesota", "ABD Amerika Basketbol Ligi",
            self.fixture.kickoff, "iddaa.com", "nba-match",
        )
        catalog = [
            {"league": "catalog_nba_slug", "sport": "basketball", "name": "NBA", "kind": "game"},
        ]
        client = FakeDinoClient(leagues=catalog, as_of=self.now.isoformat())
        provider = self.provider(client)
        assert provider._resolve_league(fixture, catalog) == "catalog_nba_slug"
        assert provider._league_name_candidates(fixture) == {
            "abd amerika basketbol ligi", "nba",
            "national basketball association", "usa nba",
        }

    def test_iddaa_city_only_nba_team_names_match_exact_official_franchise_names(self):
        aliases = DinoIddaaOddsProvider.NBA_TEAM_ALIASES
        for city, franchise in aliases.items():
            assert DinoIddaaOddsProvider._team_identity(city, "basketball") == franchise
            assert DinoIddaaOddsProvider._team_identity(franchise, "basketball") == franchise
        assert DinoIddaaOddsProvider._team_identity("LA Clippers", "basketball") == "los angeles clippers"
        assert DinoIddaaOddsProvider._team_identity("LA Lakers", "basketball") == "los angeles lakers"

    def test_nba_team_alias_does_not_make_fuzzy_or_partial_matches(self):
        assert DinoIddaaOddsProvider._team_identity("New York", "basketball") != DinoIddaaOddsProvider._team_identity("New York Nets", "basketball")
        assert DinoIddaaOddsProvider._team_identity("LA Clippers", "basketball") != DinoIddaaOddsProvider._team_identity("Los Angeles Lakers", "basketball")
        assert DinoIddaaOddsProvider._team_identity("Milwaukee", "football") == "milwaukee"

    def test_iddaa_nba_alias_refuses_ambiguous_catalogue_matches(self):
        fixture = Fixture(
            "basketball", "Milwaukee", "Minnesota", "ABD Amerika Basketbol Ligi",
            self.fixture.kickoff, "iddaa.com", "nba-match",
        )
        catalog = [
            {"league": "nba_a", "sport": "basketball", "name": "NBA", "kind": "game"},
            {"league": "nba_b", "sport": "basketball", "name": "National Basketball Association", "kind": "game"},
        ]
        client = FakeDinoClient(leagues=catalog, as_of=self.now.isoformat())
        provider = self.provider(client)
        assert provider._resolve_league(fixture, catalog) is None

    def test_exact_league_override_is_supported(self):
        fixture = Fixture(
            "football", "Home FC", "Away FC", "My Local League",
            self.fixture.kickoff, "SportScore", "ss-local",
        )
        client = FakeDinoClient([self.event()], as_of=self.now.isoformat())
        provider = self.provider(
            client, league_map={"football:My Local League": "epl"}
        )
        snapshot, _ = provider.fetch_for_fixtures([fixture], now=self.now)
        assert snapshot.lookup(fixture) is not None

    def test_basketball_spread_only_maps_supported_home_probability(self):
        fixture = Fixture(
            "basketball", "Home Hoops", "Away Hoops", "NBA",
            self.fixture.kickoff, "SportScore", "ss-basket-1",
        )
        event = {
            "id": "1123456789abcdef0123456789abcdef",
            "kind": "game", "sport": "basketball", "league": "nba",
            "start_time": fixture.kickoff.isoformat(),
            "live": False, "status": "scheduled",
            "home": {"name": "Home Hoops"}, "away": {"name": "Away Hoops"},
            "books": [{
                "key": "iddaa_tr", "markets": [
                    self.market("moneyline", outcomes=[
                        {"side": "home", "price": "1.80"},
                        {"side": "away", "price": "2.00"},
                    ]),
                    self.market("spread", outcomes=[
                        {"side": "home", "point": "-5.5", "price": "1.91"},
                        {"side": "away", "point": "5.5", "price": "1.91"},
                    ]),
                ],
            }],
        }
        client = FakeDinoClient(
            [event],
            leagues=[{"league": "nba", "sport": "basketball", "name": "NBA", "kind": "game"}],
            as_of=self.now.isoformat(),
        )
        snapshot, _ = self.provider(client).fetch_for_fixtures(
            [fixture], now=self.now
        )
        assert snapshot.lookup(fixture) == {
            "home_win": 1.80,
            "away_win": 2.00,
            "home_margin_over_5_5": 1.91,
        }

    def test_client_sends_bearer_key_only_in_header(self):
        class Response:
            status_code = 200
            headers = {}
            def json(self):
                return {"books": [{"key": "iddaa_tr"}]}
            def close(self):
                pass

        class Session:
            def __init__(self):
                self.headers = {}
                self.call = None
            def get(self, url, **kwargs):
                self.call = (url, kwargs)
                return Response()

        session = Session()
        client = DinoMarketsClient("test-secret-never-log", session=session, max_retries=0)
        assert client.list_books()[0]["key"] == "iddaa_tr"
        url, kwargs = session.call
        assert "test-secret-never-log" not in url
        assert session.headers["Authorization"] == "Bearer test-secret-never-log"
        assert "test-secret-never-log" not in str(kwargs.get("params"))

    def test_odds_request_always_selects_iddaa_tr_on_wire(self):
        class Response:
            status_code = 200
            headers = {}
            def json(self):
                return {"events": [], "as_of": "2026-12-21T10:00:00Z"}
            def close(self):
                pass

        class Session:
            def __init__(self):
                self.headers = {}
                self.call = None
            def get(self, url, **kwargs):
                self.call = (url, kwargs)
                return Response()

        session = Session()
        client = DinoMarketsClient("test-secret", session=session, max_retries=0)
        client.get_odds(
            "epl",
            start_after="2026-12-21T10:00:00Z",
            start_before="2026-12-22T10:00:00Z",
            markets="moneyline_3way,total",
            limit=20,
        )
        assert session.call is not None
        assert session.call[1]["params"]["books"] == "iddaa_tr"
        assert session.call[1]["params"]["league"] == "epl"
        assert "test-secret" not in session.call[0]
        assert "test-secret" not in str(session.call[1]["params"])

    def test_http_error_does_not_echo_api_key(self):
        class Response:
            status_code = 401
            headers = {}
            def json(self):
                raise AssertionError("401 yanıtı JSON olarak okunmamalı")
            def close(self):
                pass

        class Session:
            def __init__(self):
                self.headers = {}
            def get(self, url, **kwargs):
                return Response()

        client = DinoMarketsClient("top-secret", session=Session(), max_retries=0)
        try:
            client.list_books()
        except DataSourceError as exc:
            assert "401" in str(exc)
            assert "top-secret" not in str(exc)
        else:
            raise AssertionError("401 DataSourceError üretmeliydi")

    def test_config_reads_key_and_enforces_credit_budgets(self):
        with patch.dict(os.environ, {
            "DINO_API_KEY": "credential",
            "DINO_MAX_ODDS_EVENTS_PER_RUN": "60",
            "DINO_MAX_LEAGUE_QUERIES": "20",
        }, clear=True):
            config = EngineConfig.from_env()
        assert config.dino_api_key == "credential"
        assert config.dino_max_odds_events_per_run == 60
        assert config.dino_max_league_queries == 20

    def test_dino_parity_flag_defaults_to_false_and_can_be_explicitly_enabled(self):
        with patch.dict(os.environ, {}, clear=True):
            config = EngineConfig.from_env()
        assert config.dino_iddaa_parity_verified is False

        with patch.dict(
            os.environ, {"IDDAA_DINO_PARITY_VERIFIED": "true"}, clear=True
        ):
            config = EngineConfig.from_env()
        assert config.dino_iddaa_parity_verified is True

    def test_dino_parity_flag_rejects_ambiguous_values(self):
        with patch.dict(
            os.environ, {"IDDAA_DINO_PARITY_VERIFIED": "maybe"}, clear=True
        ):
            try:
                EngineConfig.from_env()
            except Exception as exc:
                assert "IDDAA_DINO_PARITY_VERIFIED" in str(exc)
            else:
                raise AssertionError("Belirsiz fiyat paritesi ayarı reddedilmeliydi")

    def test_config_rejects_quality_threshold_below_75(self):
        with patch.dict(os.environ, {
            "ENGINE_MIN_DATA_QUALITY": "74",
        }, clear=True):
            try:
                EngineConfig.from_env()
            except ConfigurationError as exc:
                assert "ENGINE_MIN_DATA_QUALITY" in str(exc)
            else:
                raise AssertionError("75 altındaki veri kalite eşiği reddedilmeliydi")

    def test_config_rejects_budget_above_limit(self):
        with patch.dict(os.environ, {
            "DINO_MAX_ODDS_EVENTS_PER_RUN": "1001",
        }, clear=True):
            try:
                EngineConfig.from_env()
            except Exception as exc:
                assert "DINO_MAX_ODDS_EVENTS_PER_RUN" in str(exc)
            else:
                raise AssertionError("1000 üzerindeki günlük bütçe reddedilmeliydi")
