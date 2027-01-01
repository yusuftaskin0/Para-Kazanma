from datetime import datetime, timedelta, timezone

from scripts.engine.data.iddaa_com import IddaaComClient, IddaaComOddsProvider
from scripts.engine.errors import DataValidationError
from scripts.engine.schemas import Fixture

NOW = datetime(2026, 12, 21, 16, 0, tzinfo=timezone.utc)


class FakeIddaaClient:
    def __init__(self, competitions, football=None, basketball=None):
        self.competitions = competitions
        self.events = {1: football or [], 2: basketball or []}
        self.calls = []
        self.timestamp_evidence = None
    def source_timestamp_evidence(self):
        return self.timestamp_evidence or {
            "verified": False,
            "source": None,
            "observation_count": 0,
            "missing_count": 0,
            "source_updated_at": None,
            "oldest_observed_at": None,
            "newest_observed_at": None,
        }
    def list_competitions(self):
        return self.competitions
    def get_events(self, sport_id):
        self.calls.append(sport_id)
        return self.events[sport_id]


def make_fixture(sport="football", competition="League", home="Home", away="Away"):
    return Fixture(
        sport, home, away, competition, NOW + timedelta(hours=2),
        "SportScore", f"{sport}-provider-id",
    )


def football_event(*, mbs=1, home="Home", away="Away", competition_id=10):
    return {
        "i": 123, "d": (NOW + timedelta(hours=2)).timestamp(),
        "ci": competition_id, "hn": home, "an": away, "mbc": mbs,
        "m": [
            {"t": 1, "st": 1, "o": [
                {"n": "1", "odd": 1.8}, {"n": "0", "odd": 3.4}, {"n": "2", "odd": 4.2},
            ]},
            {"t": 2, "st": 101, "sov": "2.5", "o": [
                {"n": "Alt", "odd": 2.0}, {"n": "Üst", "odd": 1.8},
            ]},
            {"t": 2, "st": 89, "o": [
                {"n": "Var", "odd": 1.9}, {"n": "Yok", "odd": 1.9},
            ]},
            {"t": 2, "st": 92, "o": [
                {"n": "1 ve 0", "odd": 1.25}, {"n": "1 ve 2", "odd": 1.3},
                {"n": "0 ve 2", "odd": 1.7},
            ]},
        ],
    }


class FakeSportScoreSearch:
    def __init__(self, slugs=None, responses=None):
        self.slugs = slugs or {}
        self.responses = responses or {}
        self.calls = []

    def search(self, query, *, sport, limit, max_retries, timeout, max_slot_wait):
        self.calls.append((query, sport))
        if query in self.responses:
            return self.responses[query]
        slug = self.slugs.get(query)
        return {"teams": [{"name": query, "slug": slug}]} if slug else {"teams": []}


def test_december_29_live_identity_aliases_remain_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    league_pairs = [
        ("English Football League One", "İngiltere 1. Lig"),
        ("English Football League Two", "İngiltere 2. Lig"),
        ("Welsh Premier League", "Galler Premier Lig"),
        ("Australia W-League", "Avustralya Kadınlar A Lig"),
        ("Oman Professional League", "Umman Ligi"),
        ("Jordan Premier League", "Ürdün Pro Ligi"),
        ("Zambia Super League", "Zambiya Süper Lig"),
    ]
    for source, expected in league_pairs:
        assert provider._normalize_competition(source) == provider._normalize(expected)

    team_pairs = [
        ("İngiltere 1. Lig", "Cambridge", "Cambridge United"),
        ("İngiltere 1. Lig", "Doncaster", "Doncaster Rovers"),
        ("İngiltere 1. Lig", "Stockport", "Stockport County"),
        ("İngiltere 1. Lig", "Huddersfield", "Huddersfield Town"),
        ("İngiltere 1. Lig", "Plymouth", "Plymouth Argyle"),
        ("İngiltere 1. Lig", "MK Dons", "Milton Keynes Dons"),
        ("İngiltere Championship", "West Bromwich", "West Bromwich Albion"),
        ("İngiltere Championship", "Preston", "Preston North End"),
        ("İngiltere 2. Lig", "Oldham", "Oldham Athletic"),
        ("Mısır 2. LİG", "Kahrabaa Ismailia", "Kahraba Ismailia"),
        ("Mısır 2. LİG", "La Viena FC", "La Viena"),
        ("Suudi Arabistan 1. Lig", "Damac FC", "Damac"),
        ("Suudi Arabistan 1. Lig", "AL Jabalain FC", "Al-Jabalain"),
        ("Irak Ligi", "AL Nafit Maysan", "Naft Missan"),
        ("Irak Ligi", "AL Gharaf", "Al Gharraf"),
        ("Galler Premier Lig", "TNS", "The New Saints"),
        ("Galler Premier Lig", "Holywell Town", "Holywell"),
        ("Galler Premier Lig", "Cardiff Metropolitan", "Cardiff Metropolitan University"),
        ("Galler Premier Lig", "Barry Town", "Barry Town United"),
        ("Avustralya Kadınlar A Lig", "Central Coast Marin. (K)", "Central Coast Mariners Women"),
        ("Avustralya Kadınlar A Lig", "Melbourne City FC (K)", "Melbourne City Women"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "AL Wahda FC", "Al Wahda(UAE)"),
        ("Umman Ligi", "Al Nahda", "Al Nahda SC"),
        ("Portekiz Premier Lig", "Alverca FC", "Alverca"),
    ]
    for competition, source, expected in team_pairs:
        normalized, aliased = provider._normalize_team(source, competition)
        assert aliased is True
        assert normalized == provider._normalize(expected)

    # The same short name in another competition must not inherit a scoped alias.
    assert provider._normalize_team("Cambridge", "unrelated competition") == ("cambridge", False)


def test_live_verified_league_and_scoped_team_aliases_are_exact_and_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)

    assert provider._normalize_competition("B.League One") == provider._normalize("Japonya B2.Ligi")
    assert provider._normalize_competition("Chinese Basketball Association") == provider._normalize("Çin CBA")
    assert provider._normalize_competition("Thai League 1") == provider._normalize("Tayland 1.Lig")
    assert provider._normalize_competition("Thai League 2") == provider._normalize("Tayland 2.Lig")

    assert provider._normalize_team("Chaves", "Portekiz 2. Lig") == ("gd chaves", True)
    assert provider._normalize_team("Torreense", "Portekiz 2. Lig") == ("scu torreense", True)
    assert provider._normalize_team("C Mariners", "Avustralya A-Ligi") == ("central coast mariners", True)
    assert provider._normalize_team("C Mariners", "unrelated competition") == ("c mariners", False)
    assert provider._normalize_team("AL Julan", "Irak Ligi") == ("al jolan sc", True)
    assert provider._normalize_team("Sukhothai FC", "Tayland 1.Lig") == ("sukhothai", True)
    assert provider._normalize_team("Al Najma", "Bahreyn Premier Lig") == ("najma manama", True)


def test_discover_mbs_one_iddaa_fixtures_uses_exact_search_slugs_and_prices_same_event():
    event = football_event()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}], football=[event])
    sportscore = FakeSportScoreSearch({"Home": "home-canonical", "Away": "away-canonical"})
    provider = IddaaComOddsProvider(client, clock=lambda: NOW)

    fixtures, discovery = provider.discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert discovery["search_errors"] == [], discovery["search_errors"]
    assert discovery["search_requests"] == 2, discovery["search_requests"]
    assert len(fixtures) == 1, discovery
    fixture = fixtures[0]
    assert fixture.provider == "iddaa.com"
    assert fixture.provider_match_id == "123"
    assert fixture.source_payload["home_slug"] == "home-canonical"
    assert fixture.source_payload["away_slug"] == "away-canonical"
    assert discovery["supplemental_fixtures_created"] == 1
    assert discovery["search_requests"] == 2

    snapshot, stats = provider.fetch_for_fixtures(fixtures, now=NOW)
    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert snapshot.iddaa_event_id_for(fixture) == "123"
    assert stats["fixtures_priced"] == 1
    assert stats["events_identity_matched"] == 1


def test_discover_supplemental_fixture_uses_only_explicit_team_aliases():
    event = football_event(home="Home FC", away="Away")
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}], football=[event])
    sportscore = FakeSportScoreSearch({"Home": "home-canonical", "Away": "away-canonical"})
    provider = IddaaComOddsProvider(
        client, team_map={"Home FC": "Home"}, clock=lambda: NOW
    )

    fixtures, stats = provider.discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert len(fixtures) == 1, stats
    assert fixtures[0].home_name == "home"
    assert fixtures[0].source_payload["iddaa_home_name"] == "Home FC"
    assert stats["team_aliases_applied"] == 1


def test_default_search_budget_covers_all_58_live_mbs_one_events():
    events = []
    slugs = {}
    for index in range(58):
        home, away = f"Home Club {index}", f"Away Club {index}"
        event = football_event(home=home, away=away)
        event["i"] = 2000 + index
        events.append(event)
        slugs[home] = f"home-club-{index}"
        slugs[away] = f"away-club-{index}"

    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}], football=events
    )
    sportscore = FakeSportScoreSearch(slugs)
    fixtures, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )

    assert len(fixtures) == 58, stats
    assert stats["search_requests"] == 116
    assert stats["search_budget_exhausted"] == 0
    assert stats["search_results_resolved"] == 116
    assert stats["search_results_unresolved"] == 0


def test_search_budget_supports_more_than_legacy_140_exact_team_lookups():
    events = []
    slugs = {}
    for index in range(75):
        home, away = f"Budget Home {index}", f"Budget Away {index}"
        event = football_event(home=home, away=away)
        event["i"] = 5000 + index
        events.append(event)
        slugs[home] = f"budget-home-{index}"
        slugs[away] = f"budget-away-{index}"

    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}], football=events
    )
    sportscore = FakeSportScoreSearch(slugs)
    fixtures, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
        max_searches=150,
    )

    assert len(fixtures) == 75, stats
    assert stats["search_budget_limit"] == 150
    assert stats["supplemental_fixture_budget"] == 200
    assert stats["search_requests"] == 150
    assert stats["search_budget_exhausted"] == 0


def test_default_supplemental_fixture_budget_allows_more_than_100_exact_events():
    events = []
    slugs = {}
    for index in range(120):
        home, away = f"Cap Home {index}", f"Cap Away {index}"
        event = football_event(home=home, away=away)
        event["i"] = 9000 + index
        events.append(event)
        slugs[home] = f"cap-home-{index}"
        slugs[away] = f"cap-away-{index}"

    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}], football=events
    )
    sportscore = FakeSportScoreSearch(slugs)
    fixtures, stats = IddaaComOddsProvider(
        client, clock=lambda: NOW
    ).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )

    assert len(fixtures) == 120, stats
    assert stats["supplemental_fixture_budget"] == 200
    assert stats["search_requests"] == 240
    assert stats["search_budget_exhausted"] == 0


def test_weekly_betting_aggregate_events_are_skipped_before_team_search():
    event = football_event(home="Lig 1", away="15. Hafta (9 Maç)")
    client = FakeIddaaClient(
        [{"i": 10, "n": "Fransa Lig 1 Haftalık Bahisler", "si": "1"}],
        football=[event],
    )
    sportscore = FakeSportScoreSearch({
        "Lig 1": "not-a-real-team",
        "15. Hafta (9 Maç)": "not-a-real-opponent",
    })

    fixtures, stats = IddaaComOddsProvider(
        client, clock=lambda: NOW
    ).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )

    assert fixtures == []
    assert sportscore.calls == []
    assert stats["aggregate_betting_events_skipped"] == 1
    assert stats["aggregate_betting_event_samples"][0]["event_id"] == "123"


def test_search_budget_exhaustion_is_reported_separately_from_not_found():
    event = football_event()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}], football=[event])
    sportscore = FakeSportScoreSearch({"Home": "home-canonical"})
    _, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
        max_searches=1,
    )

    assert stats["search_requests"] == 1
    assert stats["search_results_resolved"] == 1
    assert stats["search_results_unresolved"] == 0
    assert stats["search_budget_exhausted"] == 1
    assert stats["missing_away_slug"] == 1


def test_discover_mbs_one_skips_fuzzy_or_ambiguous_team_search_results():
    event = football_event()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}], football=[event])
    sportscore = FakeSportScoreSearch(responses={
        "Home": {"teams": [{"name": "Home FC", "slug": "home-fc"}]},
        "Away": {"teams": [
            {"name": "Away", "slug": "away-one"},
            {"name": "Away", "slug": "away-two"},
        ]},
    })
    fixtures, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert fixtures == []
    assert stats["supplemental_fixtures_created"] == 0
    assert stats["missing_home_slug"] == 1
    assert stats["ambiguous_team_searches"] == 1


def test_exact_team_search_extracts_slug_from_team_url():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    slug, ambiguous = provider._exact_team_search_slug(
        {"results": [{"type": "team", "name": "Home", "url": "https://sportscore.io/team/home-canonical/"}]},
        "Home",
    )
    assert slug == "home-canonical"
    assert ambiguous is False


def test_discovery_continues_when_one_sport_event_feed_fails():
    basketball_event = {
        "i": 456, "d": (NOW + timedelta(hours=2)).timestamp(),
        "ci": 20, "hn": "Home", "an": "Away", "mbc": 1, "m": [],
    }

    class PartiallyUnavailableIddaaClient(FakeIddaaClient):
        def get_events(self, sport_id):
            if sport_id == 1:
                raise RuntimeError("football feed temporarily unavailable")
            return super().get_events(sport_id)

    client = PartiallyUnavailableIddaaClient(
        [{"i": 20, "n": "League", "si": "2"}], basketball=[basketball_event]
    )
    sportscore = FakeSportScoreSearch({"Home": "home-canonical", "Away": "away-canonical"})
    fixtures, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert len(fixtures) == 1
    assert fixtures[0].sport == "basketball"
    assert stats["status"] == "PARTIAL"
    assert stats["sports_failed"] == ["football"]
    assert stats["event_feed_errors"][0]["sport"] == "football"


def test_discover_mbs_one_skips_events_already_covered_by_exact_sportscore_fixture():
    fixture = make_fixture()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[football_event()])
    sportscore = FakeSportScoreSearch()
    fixtures, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
        sportscore, [fixture], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert fixtures == []
    assert stats["existing_fixture_matches"] == 1
    assert sportscore.calls == []


def test_discover_mbs_one_skips_unsupported_mbs_three_events():
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[football_event(mbs=3)])
    sportscore = FakeSportScoreSearch({"Home": "home", "Away": "away"})
    fixtures, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert fixtures == []
    assert stats["mbs_one_events"] == 0
    assert sportscore.calls == []


def test_direct_football_prices_join_only_exact_fixture_and_mbs_one():
    fixture = make_fixture()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[football_event()])
    provider = IddaaComOddsProvider(client, clock=lambda: NOW)
    snapshot, stats = provider.fetch_for_fixtures([fixture], now=NOW)
    prices = snapshot.lookup(fixture)
    assert snapshot.source == "iddaa.com:sportsbookv2"
    assert snapshot.parity_verified is True
    assert snapshot.mbs_one_verified is True
    assert prices["home_win"] == 1.8
    assert prices["draw"] == 3.4
    assert prices["away_win"] == 4.2
    assert prices["over_2_5"] == 1.8
    assert prices["under_2_5"] == 2.0
    assert prices["btts_yes"] == 1.9
    assert prices["double_chance_x2"] == 1.7
    assert stats["fixtures_priced"] == 1
    assert stats["events_mbs_one"] == 1
    assert stats["mbs_one_identity_match_rate"] == 1.0
    assert stats["mbs_one_priced_rate"] == 1.0
    assert client.calls == [1]


def test_direct_price_snapshot_is_not_fresh_without_source_timestamp_evidence():
    fixture = make_fixture()
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}],
        football=[football_event()],
    )
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )
    assert snapshot.lookup(fixture) is not None
    assert not snapshot.is_fresh(now=NOW)
    assert stats["market_timestamp_available"] is False
    assert stats["source_timestamp_verified"] is False
    assert stats["source_timestamp_observation_count"] == 0


def test_direct_price_snapshot_uses_complete_verified_last_modified_evidence():
    fixture = make_fixture()
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}],
        football=[football_event()],
    )
    client.timestamp_evidence = {
        "verified": True,
        "source": "HTTP Last-Modified",
        "observation_count": 3,
        "missing_count": 0,
        "source_updated_at": (NOW - timedelta(minutes=4)).isoformat(),
        "oldest_observed_at": (NOW - timedelta(minutes=4)).isoformat(),
        "newest_observed_at": (NOW - timedelta(minutes=2)).isoformat(),
    }
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )
    assert snapshot.is_fresh(now=NOW)
    assert snapshot.source_timestamp_source == "HTTP Last-Modified"
    assert stats["market_timestamp_available"] is True
    assert stats["source_timestamp_observation_count"] == 3
    assert stats["source_updated_at"] == (NOW - timedelta(minutes=4)).isoformat()


def test_iddaa_and_sportscore_competition_aliases_normalize_on_both_sides():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    pairs = [
        ("Zambiya Süper Lig, Grup A", "Zambia Super League"),
        ("Zambiya Süper Lig, Grup B", "Zambia Super League"),
        ("Kosta Rika Primera Lig,Açılış,Büyük Final", "Costa Rica Primera Division"),
        ("Doğu Asya Süper Ligi, C Grubu", "East Asia Super League"),
        ("Mısır Kupası", "Egyptian Scores Cup"),
        ("Cezayir 2.Lig, Merkez-Batı", "Algerian Ligue Professionnelle 2"),
        ("Suudi Arabistan Pro Lig", "Saudi Professional League"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "United Arab Emirates Adnoc Pro-League"),
        ("Fas Premier Ligi", "The Botola Pro"),
    ]
    for iddaa_label, sportscore_label in pairs:
        assert provider._normalize_competition(iddaa_label) == provider._normalize_competition(sportscore_label)

    # Scoped aliases use the canonical competition even when the incoming label is English.
    assert provider._normalize_team("AL Khlood", "Saudi Professional League") == ("al kholood", True)
    assert provider._normalize_team("AL Ettifaq FC", "Saudi Professional League") == ("al ettifaq", True)


def test_remaining_live_exact_team_aliases_are_applied_only_in_their_leagues():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    pairs = [
        ("Mısır Kupası", "Zamalek", "Zamalek SC"),
        ("Mısır Kupası", "Enppi Club", "Enppi"),
        ("Irak Ligi", "Al-Garaf", "Al Gharraf"),
        ("Suudi Arabistan Pro Lig", "AL Ettifaq FC", "Al Ettifaq"),
        ("Suudi Arabistan Pro Lig", "AL Fayha FC", "Al Fayha"),
        ("Suudi Arabistan Pro Lig", "AL Ittihad", "Al Ittihad"),
        ("Suudi Arabistan Pro Lig", "AL Taawoun FC", "Al Taawoun"),
        ("Avustralya Kadınlar A Lig", "Brisbane Roar FC (K)", "Brisbane Roar Women"),
        ("Avustralya Kadınlar A Lig", "Perth Glory (K)", "Perth Glory Women"),
        ("Fas Premier Ligi", "Wydad", "Wydad Casablanca"),
        ("Fas Premier Ligi", "AS Far Rabat", "AS FAR Rabat"),
        ("Cezayir 2.Lig, Merkez-Batı", "USM EL Harrach", "Harrach"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "AL Jazira (UAE)", "Al-Jazira(UAE)"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "FC Baniyas", "Baniyas Club"),
    ]
    for competition, source, expected in pairs:
        normalized, aliased = provider._normalize_team(source, competition)
        assert aliased is True
        assert normalized == provider._normalize(expected)
    assert provider._normalize_team("AL Ettifaq FC", "unrelated competition") == ("al ettifaq fc", False)


def test_exact_global_team_aliases_use_canonical_names_only():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    pairs = [
        ("Fujian Sturgeons", "Fujian Xunxing Sturgeons"),
        ("Guandong Southern Tigers", "Guangdong Southern Tigers"),
        ("SE Melbourne Phoenix", "South East Melbourne Phoenix"),
        ("Samsung Thunders", "Seoul Samsung Thunders"),
        ("KT Sonicboom", "Suwon KT Sonicboom"),
        ("Goyang Orions", "Goyang Sono Skygunners"),
    ]
    for source, expected in pairs:
        normalized, aliased = provider._normalize_team(source)
        assert aliased is True
        assert normalized == provider._normalize(expected)

    # Ambiguous/gendered suggestions remain deliberately unmapped.
    assert provider._normalize_team("FC Felgueiras 1932") == ("fc felgueiras 1932", False)
    assert provider._normalize_team("Illawarra Hawks") == ("illawarra hawks", False)


def test_http_response_capture_evidence_allows_optional_age_but_rejects_invalid_age():
    client = IddaaComClient()
    now = NOW
    client._source_timestamp_observations = [
        {
            "last_modified_at": None,
            "http_date_at": now - timedelta(minutes=1),
            "age_seconds": 5,
            "age_header_present": True,
            "cache_control": "no-cache, no-store, max-age=0",
        },
        {
            "last_modified_at": None,
            "http_date_at": now - timedelta(minutes=2),
            "age_seconds": None,
            "age_header_present": False,
            "cache_control": "no-cache, no-store, max-age=0",
        },
    ]
    evidence = client.source_timestamp_evidence()
    assert evidence["verified"] is False
    assert evidence["response_capture_verified"] is True
    assert evidence["http_age_observation_count"] == 1
    assert evidence["http_age_invalid_count"] == 0

    client._source_timestamp_observations[1]["age_header_present"] = True
    evidence = client.source_timestamp_evidence()
    assert evidence["response_capture_verified"] is False
    assert evidence["http_age_invalid_count"] == 1
    client.close()


def test_december_29_remaining_live_competition_and_team_aliases_are_exact():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    league_pairs = [
        ("Costa Rica Primera Division", "Kosta Rika Primera Lig"),
        ("East Asia Super League", "Doğu Asya Süper Ligi"),
        ("The Botola Pro", "Fas Premier Ligi"),
        ("Algerian Ligue Professionnelle 2", "Cezayir 2.Lig, Merkez-Batı"),
        ("Saudi Professional League", "Suudi Arabistan Pro Lig"),
        ("United Arab Emirates Adnoc Pro-League", "Birleşik Arap Emirlikleri Gulf Ligi"),
        ("Egyptian Scores Cup", "Mısır Kupası"),
    ]
    for source, expected in league_pairs:
        assert provider._normalize_competition(source) == provider._normalize(expected)

    team_pairs = [
        ("Portekiz 2. Lig", "CD Feirense", "Feirense"),
        ("Portekiz 2. Lig", "Benfica B", "SL Benfica B"),
        ("Portekiz 2. Lig", "Sporting Lisbon B", "Sporting CP B"),
        ("Irak Ligi", "Zakho FC", "Zakho SC"),
        ("Suudi Arabistan 1. Lig", "AL Adalh FC", "Al-Adalah"),
        ("Suudi Arabistan 1. Lig", "Al-Zlfe", "Al Zulfi"),
        ("Mısır 2. LİG", "Haras Hodood", "Haras El Hodood"),
        ("Japonya B.Ligi", "Shinsh Brave", "Shinshu Brave Warriors"),
        ("Japonya B.Ligi", "Brave Thunders Kawasaki", "Kawasaki Brave Thunders"),
        ("Japonya B.Ligi", "Diamond Dolphins", "Nagoya Diamond Dolphins"),
        ("Japonya B.Ligi", "Sh. Susanoo", "Shimane Susanoo Magic"),
        ("Japonya B.Ligi", "Toyama Grous", "Toyama Grouses"),
        ("Çin CBA", "Nanjing Monkey King", "Nanjing Monkey Kings"),
        ("Eurocup", "Neptunas K", "Neptunas Klaipeda"),
        ("Suudi Arabistan Pro Lig", "AL Khlood", "Al Kholood"),
        ("Suudi Arabistan Pro Lig", "AL Hazem FC", "Al Hazem"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "AL Ittihad Kalba", "Ittihad Kalba FC"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Shabab AL Ahli Dubai Club", "Shabab Al Ahli"),
        ("Umman Ligi", "Al Seeb", "Al Seeb SC"),
        ("Umman Ligi", "Sohar", "Sohar SC"),
        ("Umman Ligi", "Saham", "Saham SC"),
        ("Umman Ligi", "Oman FC", "Oman Club"),
        ("Umman Ligi", "Ibri", "Ibri SCC"),
        ("Ürdün Pro Ligi", "AL Faisaly", "Al-Faisaly Amman"),
        ("Galler Premier Lig", "Trefelin FC", "Trefelin BGC"),
        ("Fas Premier Ligi", "R Casablanca", "Raja Club Athletic"),
    ]
    for competition, source, expected in team_pairs:
        normalized, aliased = provider._normalize_team(source, competition)
        assert aliased is True
        assert normalized == provider._normalize(expected)


def test_direct_price_snapshot_accepts_fresh_non_cached_http_capture_evidence():
    fixture = make_fixture()
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}],
        football=[football_event()],
    )
    client.timestamp_evidence = {
        "verified": False,
        "response_capture_verified": True,
        "observation_count": 3,
        "missing_count": 3,
        "http_date_oldest_observed": (NOW - timedelta(minutes=2)).isoformat(),
        "http_date_newest_observed": (NOW - timedelta(minutes=1)).isoformat(),
        "http_date_observation_count": 3,
        "http_age_observation_count": 2,
        "http_age_header_present_count": 2,
        "http_age_invalid_count": 0,
        "http_age_seconds_max": 1,
        "http_cache_control_observation_count": 3,
        "http_cache_control_values": ["no-cache, no-store, max-age=0, must-revalidate"],
    }
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )
    assert snapshot.is_fresh(now=NOW)
    assert snapshot.response_capture_verified is True
    assert snapshot.source_timestamp_verified is False
    assert stats["response_capture_verified"] is True
    assert abs(stats["http_capture_lag_seconds"] - 120.0) <= 1.0
    assert stats["http_age_header_present_count"] == 2
    assert stats["http_age_invalid_count"] == 0
    assert stats["response_capture_failure_reasons"] == []

def test_direct_price_snapshot_rejects_malformed_age_header_evidence():
    fixture = make_fixture()
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}],
        football=[football_event()],
    )
    client.timestamp_evidence = {
        "verified": False,
        "response_capture_verified": True,
        "observation_count": 3,
        "missing_count": 3,
        "http_date_oldest_observed": (NOW - timedelta(minutes=2)).isoformat(),
        "http_date_newest_observed": (NOW - timedelta(minutes=1)).isoformat(),
        "http_date_observation_count": 3,
        "http_age_observation_count": 2,
        "http_age_header_present_count": 3,
        "http_age_invalid_count": 1,
        "http_age_seconds_max": 1,
        "http_cache_control_observation_count": 3,
        "http_cache_control_values": ["no-cache, no-store, max-age=0, must-revalidate"],
    }
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )
    assert snapshot.is_fresh(now=NOW) is False
    assert snapshot.response_capture_verified is False
    assert stats["response_capture_verified"] is False
    assert "HTTP_AGE_UNPARSEABLE" in stats["response_capture_failure_reasons"]


def test_direct_price_snapshot_rejects_http_date_older_than_fifteen_minutes():
    fixture = make_fixture()
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}],
        football=[football_event()],
    )
    client.timestamp_evidence = {
        "verified": False,
        "response_capture_verified": True,
        "observation_count": 2,
        "missing_count": 2,
        "http_date_oldest_observed": (NOW - timedelta(minutes=20)).isoformat(),
        "http_date_newest_observed": (NOW - timedelta(minutes=18)).isoformat(),
        "http_date_observation_count": 2,
        "http_age_observation_count": 1,
        "http_age_header_present_count": 1,
        "http_age_invalid_count": 0,
        "http_age_seconds_max": 3,
        "http_cache_control_observation_count": 2,
        "http_cache_control_values": ["no-cache, no-store, max-age=0, must-revalidate"],
    }

    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.is_fresh(now=NOW) is False
    assert snapshot.response_capture_verified is False
    assert abs(stats["http_capture_lag_seconds"] - 1200.0) <= 1.0
    assert stats["response_capture_failure_reasons"] == [
        "OLDEST_HTTP_DATE_OLDER_THAN_15_MINUTES"
    ]


def test_mbs_three_is_never_used():
    fixture = make_fixture()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[football_event(mbs=3)])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) is None
    assert stats["events_mbs_not_one"] == 1
    assert stats["events_mbs_not_one_identity_matched"] == 1
    assert stats["events_identity_matched"] == 0
    assert stats["event_details_attempted"] == 0

def test_mbs_must_be_integer_one_not_float_string_or_boolean():
    fixture = make_fixture()
    for value in (1.0, "1", True, None, 0, 3):
        client = FakeIddaaClient(
            [{"i": 10, "n": "League", "si": "1"}],
            football=[football_event(mbs=value)],
        )
        snapshot, stats = IddaaComOddsProvider(
            client, clock=lambda: NOW
        ).fetch_for_fixtures([fixture], now=NOW)
        assert snapshot.lookup(fixture) is None
        assert stats["events_mbs_not_one"] == 1
        assert stats["events_mbs_not_one_identity_matched"] == 1
        assert stats["events_identity_matched"] == 0


def test_non_mbs_one_exact_identity_is_diagnosed_but_never_priced():
    fixture = make_fixture()
    eligible = football_event()
    excluded = football_event(mbs=3)
    excluded["i"] = 124
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}],
        football=[eligible, excluded],
    )

    snapshot, stats = IddaaComOddsProvider(
        client, clock=lambda: NOW
    ).fetch_for_fixtures([fixture], now=NOW)

    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["events_mbs_one"] == 1
    assert stats["events_mbs_not_one"] == 1
    assert stats["events_identity_matched"] == 1
    assert stats["events_mbs_not_one_identity_matched"] == 1
    assert stats["events_mbs_not_one_identity_matched_by_sport"]["football"] == 1
    assert stats["fixtures_priced_by_sport"]["football"] == 1
    assert stats["events_mbs_not_one_identity_samples"][0]["mbc"] == 3


def test_team_names_are_not_fuzzy_matched():
    fixture = make_fixture()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[football_event(home="Home FC")])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) is None
    assert stats["team_name_mismatches"] == 1


def test_event_without_same_kickoff_fixture_is_not_counted_as_team_mismatch():
    fixture = make_fixture()
    event = football_event(home="Different Home", away="Different Away")
    event["d"] = (NOW + timedelta(hours=3)).timestamp()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}], football=[event])

    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.lookup(fixture) is None
    assert stats["events_without_fixture_at_kickoff"] == 1
    assert stats["events_without_competition_fixture_at_kickoff"] == 0
    assert stats["team_name_mismatches"] == 0
    assert stats["team_name_mismatch_samples"] == []


def test_event_without_same_competition_fixture_is_not_counted_as_team_mismatch():
    fixture = make_fixture(competition="Another League")
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}],
        football=[football_event(home="Different Home", away="Different Away")],
    )

    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.lookup(fixture) is None
    assert stats["events_without_fixture_at_kickoff"] == 0
    assert stats["events_without_competition_fixture_at_kickoff"] == 1
    assert stats["team_name_mismatches"] == 0


def test_competition_alias_must_be_explicit():
    fixture = make_fixture(competition="Saudi Arabia Division 1")
    event = football_event(competition_id=11)
    client = FakeIddaaClient([{"i": 11, "n": "Suudi Arabistan 1. Lig", "si": "1"}],
                             football=[event])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) is not None
    assert stats["fixtures_priced"] == 1


def test_basketball_maps_overtime_winner_spread_and_total():
    fixture = make_fixture(sport="basketball")
    event = {
        "i": 456, "d": fixture.kickoff.timestamp(), "ci": 20,
        "hn": "Home", "an": "Away", "mbc": 1,
        "m": [
            {"t": 1, "st": 2, "o": [{"n": "1", "odd": 1.7}, {"n": "2", "odd": 2.1}]},
            {"t": 2, "st": 113, "sov": "-5.5", "o": [{"n": "1", "odd": 1.91}, {"n": "2", "odd": 1.91}]},
            {"t": 2, "st": 114, "sov": "220.5", "o": [{"n": "Alt", "odd": 1.9}, {"n": "Üst", "odd": 1.9}]},
        ],
    }
    client = FakeIddaaClient([{"i": 20, "n": "League", "si": "2"}], basketball=[event])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    prices = snapshot.lookup(fixture)
    assert prices["home_win"] == 1.7
    assert prices["away_win"] == 2.1
    assert prices["home_margin_over_5_5"] == 1.91
    assert prices["over_220_5"] == 1.9
    assert prices["under_220_5"] == 1.9
    assert stats["fixtures_priced"] == 1


def test_duplicate_iddaa_events_are_quarantined():
    fixture = make_fixture()
    event1 = football_event()
    event2 = dict(event1, i=124)
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[event1, event2])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) is None
    assert stats["ambiguous_events_skipped"] == 1


def test_unknown_competition_is_reported_not_fuzzy_matched():
    fixture = make_fixture(competition="Unlisted League")
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[football_event()])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) is None
    assert "Unlisted League" in stats["unmapped_competitions"]

def test_explicit_team_alias_is_used_but_fuzzy_matching_is_not():
    fixture = make_fixture()
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}],
        football=[football_event(home="Home FC")],
    )
    provider = IddaaComOddsProvider(
        client, team_map={"Home FC": "Home"}, clock=lambda: NOW
    )
    snapshot, stats = provider.fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) is not None
    assert stats["team_aliases_applied"] == 1
    assert IddaaComOddsProvider.parse_team_map('{"Home FC":"Home"}') == {"home fc": "Home"}

def test_league_alias_normalization_is_case_and_whitespace_insensitive():
    fixture = make_fixture(competition="  english premier league  ", home="Chelsea", away="Aston Villa")
    event = football_event(home="Chelsea", away="Aston Villa", competition_id=30)
    client = FakeIddaaClient(
        [{"i": 30, "n": "İngiltere Premier Lig", "si": "1"}], football=[event]
    )

    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["fixtures_priced"] == 1


def test_live_observed_fiba_europe_cup_alias_prices_exact_fixture():
    fixture = make_fixture(
        sport="basketball", competition="FIBA Europe Cup",
        home="Bakken Bears", away="Denizli Basket",
    )
    event = {
        "i": 3400907, "d": fixture.kickoff.timestamp(), "ci": 70,
        "hn": "Bakken Bears", "an": "Denizli Basket", "mbc": 1,
        "m": [{"t": 1, "st": 2, "o": [{"n": "1", "odd": 1.8}, {"n": "2", "odd": 2.0}]}],
    }
    client = FakeIddaaClient(
        [{"i": 70, "n": "Europe Kupası", "si": "2"}], basketball=[event]
    )

    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.lookup(fixture) == {"home_win": 1.8, "away_win": 2.0}
    assert stats["fixtures_priced"] == 1


def test_iddaa_event_timestamp_milliseconds_is_parsed_for_price_matching():
    fixture = make_fixture()
    event = football_event()
    event["d"] = fixture.kickoff.timestamp() * 1000
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}], football=[event]
    )

    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["fixtures_priced"] == 1


def test_live_verified_premier_league_alias_prices_exact_fixture():
    fixture = make_fixture(competition="English Premier League", home="Chelsea", away="Aston Villa")
    event = football_event(home="Chelsea", away="Aston Villa", competition_id=30)
    client = FakeIddaaClient([{"i": 30, "n": "İngiltere Premier Lig", "si": "1"}],
                             football=[event])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["fixtures_priced"] == 1


def test_live_verified_inter_team_and_supercup_aliases():
    fixture = make_fixture(competition="EA SPORTS FC Supercup", home="Inter Milan", away="Lazio")
    event = football_event(home="Inter", away="Lazio", competition_id=31)
    client = FakeIddaaClient([{"i": 31, "n": "İtalya Süper Kupa", "si": "1"}],
                             football=[event])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["team_aliases_applied"] == 1


def test_live_verified_turkish_first_league_aliases_join_exact_fixture():
    fixture = make_fixture(
        competition="Turkish First League", home="Manisa Futbol Kulübü", away="Sariyer"
    )
    event = football_event(home="Manisa FK", away="Sarıyer", competition_id=41)
    client = FakeIddaaClient(
        [{"i": 41, "n": "Türkiye 1. Lig", "si": "1"}], football=[event]
    )
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["fixtures_priced"] == 1
    assert stats["team_aliases_applied"] == 2

def test_live_verified_nba_and_euroleague_aliases_are_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    assert provider._normalize_team("Charlotte", "ABD Amerika Basketbol Ligi") == ("charlotte hornets", True)
    assert provider._normalize_team("Atlanta", "ABD Amerika Basketbol Ligi") == ("atlanta hawks", True)
    assert provider._normalize_team("Detroit", "ABD Amerika Basketbol Ligi") == ("detroit pistons", True)
    assert provider._normalize_team("Miami", "ABD Amerika Basketbol Ligi") == ("miami heat", True)
    assert provider._normalize_team("Chicago", "ABD Amerika Basketbol Ligi") == ("chicago bulls", True)
    assert provider._normalize_team("Philadelphia", "ABD Amerika Basketbol Ligi") == ("philadelphia 76ers", True)
    assert provider._normalize_team("Bayern Münih", "Euroleague") == ("bayern munchen", True)
    assert provider._normalize_team("Asvel Villeurbanne", "Euroleague") == ("lyon-villeurbanne", True)
    assert provider._normalize_team("Charlotte", "Başka Lig") == ("charlotte", False)

def test_default_team_aliases_are_scoped_to_the_verified_competition():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)

    assert provider._normalize_team("Inter", "İtalya Süper Kupa") == ("inter milan", True)
    assert provider._normalize_team("Inter", "Başka Lig") == ("inter", False)
    assert provider._normalize_team("Braga", "Portekiz Premier Lig") == ("sporting braga", True)
    assert provider._normalize_team("Braga", "Başka Lig") == ("braga", False)

def test_live_audited_english_club_aliases_are_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)

    championship = {
        "Wolverhampton": "wolverhampton wanderers",
        "West Bromwich": "west bromwich albion",
        "West Ham": "west ham united",
        "Charlton": "charlton athletic",
        "Birmingham": "birmingham city",
    }
    for source, expected in championship.items():
        assert provider._normalize_team(source, "İngiltere Championship") == (expected, True)
        assert provider._normalize_team(source, "Başka Lig") == (source.casefold(), False)

    assert provider._normalize_team("Brighton", "İngiltere Premier Lig") == (
        "brighton hove albion", True
    )
    assert provider._normalize_team("Brighton", "İngiltere Championship") == (
        "brighton", False
    )


def test_2026_12_24_exact_probe_aliases_are_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)

    aliases = {
        ("Bali United FC", "Bali United"),
        ("Persebaya", "Persebaya Surabaya"),
        ("Persija Jakarta", "Persatuan Sepakbola Indonesia Jakarta"),
        ("Dewa United", "Dewa United FC"),
        ("Persijap Jepara", "Persatuan Sepakbola Indonesia Jepara"),
        ("PSM Makassar", "Persatuan Sepakbola Makassar"),
        ("Albans City", "St Albans City"),
        ("Charleroi", "RC Sporting Charleroi"),
        ("Nanterre 92", "Nanterre"),
        ("Dijon Basket", "Dijon"),
    }
    for source, expected in aliases:
        assert provider._normalize_team(source, (
            "Fransa Pro A" if source in {"Nanterre 92", "Dijon Basket"}
            else "İngiltere Isthmian Ligi" if source == "Albans City"
            else "Belçika Pro Lig" if source == "Charleroi"
            else "Endonezya 1. Lig"
        )) == (expected.casefold(), True)
        normalized, applied = provider._normalize_team(source, "Unrelated Competition")
        assert normalized == source.casefold()
        assert applied is False


def test_exact_probe_competition_aliases_are_normalized():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    assert provider._normalize_competition("Liga Portugal 2") == provider._normalize("Portekiz 2. Lig")
    assert provider._normalize_competition("Australia A-League") == provider._normalize("Avustralya A-Ligi")
    assert provider._normalize_competition("ENG National League North") == provider._normalize(
        "İngiltere Amatör Konferans Ligi Kuzey"
    )


def test_live_verified_nba_aliases_map_direct_basketball_markets():
    fixture = make_fixture(
        sport="basketball", competition="National Basketball Association",
        home="Cleveland Cavaliers", away="New York Knicks",
    )
    event = {
        "i": 789, "d": fixture.kickoff.timestamp(), "ci": 40,
        "hn": "Cleveland", "an": "New York", "mbc": 1,
        "m": [
            {"t": 1, "st": 2, "o": [{"n": "1", "odd": 1.75}, {"n": "2", "odd": 2.05}]},
            {"t": 2, "st": 113, "sov": "-5.5", "o": [{"n": "1", "odd": 1.91}, {"n": "2", "odd": 1.91}]},
            {"t": 2, "st": 114, "sov": "220.5", "o": [{"n": "Alt", "odd": 1.9}, {"n": "Üst", "odd": 1.9}]},
        ],
    }
    client = FakeIddaaClient(
        [{"i": 40, "n": "ABD Amerika Basketbol Ligi", "si": "2"}],
        basketball=[event],
    )
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    prices = snapshot.lookup(fixture)
    assert prices["home_win"] == 1.75
    assert prices["away_win"] == 2.05
    assert prices["home_margin_over_5_5"] == 1.91
    assert prices["over_220_5"] == 1.9
    assert stats["team_aliases_applied"] == 2


def test_iddaa_join_allows_small_kickoff_drift_with_exact_identity():
    fixture = make_fixture()
    event = football_event()
    event["d"] = fixture.kickoff.timestamp() + 4 * 60
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[event])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) is not None
    assert stats["fixtures_priced"] == 1


def test_iddaa_join_rejects_kickoff_drift_over_five_minutes():
    fixture = make_fixture()
    event = football_event()
    event["d"] = fixture.kickoff.timestamp() + 6 * 60
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[event])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) is None
    assert stats["kickoff_mismatches"] == 1
    assert stats["events_without_fixture_at_kickoff"] == 0


def test_live_observed_japanese_cup_competition_alias_joins_exact_event():
    fixture = make_fixture(
        competition="Japanese Emperor's Cup",
        home="Sanfrecce Hiroshima",
        away="Gamba Osaka",
    )
    event = football_event(
        home="Sanfrecce Hiroshima",
        away="Gamba Osaka",
        competition_id=50,
    )
    client = FakeIddaaClient(
        [{"i": 50, "n": "Japonya İmparatorluk Kupası", "si": "1"}],
        football=[event],
    )
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )
    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["fixtures_priced"] == 1


def test_live_observed_euroleague_team_aliases_join_exact_event():
    fixtures = [
        Fixture(
            "basketball", "Besiktas", "Fenerbahçe Tarfin", "EuroLeague",
            NOW + timedelta(hours=2), "SportScore", "euroleague-event-501",
        ),
        Fixture(
            "basketball", "Hapoel Tel Aviv", "Partizan Mozzart Bet Beograd", "EuroLeague",
            NOW + timedelta(hours=2), "SportScore", "euroleague-event-502",
        ),
    ]
    events = [
        {
            "i": 501, "d": fixtures[0].kickoff.timestamp(), "ci": 51,
            "hn": "Beşiktaş", "an": "Fenerbahçe", "mbc": 1,
            "m": [{"t": 1, "st": 2, "o": [{"n": "1", "odd": 1.8}, {"n": "2", "odd": 2.0}]}],
        },
        {
            "i": 502, "d": fixtures[1].kickoff.timestamp(), "ci": 51,
            "hn": "Hap Tel Aviv", "an": "Partizan", "mbc": 1,
            "m": [{"t": 1, "st": 2, "o": [{"n": "1", "odd": 1.7}, {"n": "2", "odd": 2.1}]}],
        },
    ]
    client = FakeIddaaClient(
        [{"i": 51, "n": "Euroleague", "si": "2"}],
        basketball=events,
    )
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        fixtures, now=NOW
    )
    assert snapshot.lookup(fixtures[0]) == {"home_win": 1.8, "away_win": 2.0}
    assert snapshot.lookup(fixtures[1]) == {"home_win": 1.7, "away_win": 2.1}
    assert stats["fixtures_priced"] == 2
    assert stats["team_aliases_applied"] == 4


def test_live_observed_nba_short_team_names_join_exact_event():
    fixture = make_fixture(
        sport="basketball",
        competition="National Basketball Association",
        home="Washington Wizards",
        away="Toronto Raptors",
    )
    event = {
        "i": 503, "d": fixture.kickoff.timestamp(), "ci": 52,
        "hn": "Washington", "an": "Toronto", "mbc": 1,
        "m": [{"t": 1, "st": 2, "o": [{"n": "1", "odd": 1.9}, {"n": "2", "odd": 1.9}]}],
    }
    client = FakeIddaaClient(
        [{"i": 52, "n": "ABD Amerika Basketbol Ligi", "si": "2"}],
        basketball=[event],
    )
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )
    assert snapshot.lookup(fixture) == {"home_win": 1.9, "away_win": 1.9}
    assert stats["fixtures_priced"] == 1
    assert stats["team_aliases_applied"] == 2


def test_live_observed_japanese_cup_short_team_names_join_exact_fixtures():
    fixture_rows = [
        ("Shimizu S-Pulse", "Kashima Antlers", "iddaa-jp-1"),
        ("Machida Zelvia", "Kashiwa Reysol", "iddaa-jp-2"),
        ("Yokohama FC", "Yokohama F. Marinos", "iddaa-jp-3"),
    ]
    fixtures = [
        Fixture(
            "football", home, away, "Japanese Emperor's Cup",
            NOW + timedelta(hours=2), "SportScore", match_id,
        )
        for home, away, match_id in fixture_rows
    ]
    events = [
        football_event(home="Shimizu", away="Kashima", competition_id=60),
        football_event(home="FC Machida Zelvia", away="Kashiwa", competition_id=60),
        football_event(home="Yokohama", away="Yokohama Marinos", competition_id=60),
    ]
    for index, event in enumerate(events, start=601):
        event["i"] = index
    client = FakeIddaaClient(
        [{"i": 60, "n": "Japonya İmparatorluk Kupası", "si": "1"}],
        football=events,
    )
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        fixtures, now=NOW
    )
    for fixture in fixtures:
        assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["fixtures_priced"] == 3
    assert stats["team_aliases_applied"] == 6


def test_live_observed_nba_city_names_resolve_to_exact_team_aliases_and_prices():
    event = football_event(
        home="Milwaukee", away="Minnesota", competition_id=20
    )
    event["m"] = [{
        "t": 1, "st": 2,
        "o": [{"n": "1", "odd": 1.8}, {"n": "2", "odd": 2.1}],
    }]
    client = FakeIddaaClient(
        [{"i": 20, "n": "ABD Amerika Basketbol Ligi", "si": "2"}],
        basketball=[event],
    )
    sportscore = FakeSportScoreSearch({
        "Milwaukee Bucks": "milwaukee-bucks",
        "Minnesota Timberwolves": "minnesota-timberwolves",
    })
    provider = IddaaComOddsProvider(client, clock=lambda: NOW)

    fixtures, discovery = provider.discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert len(fixtures) == 1, discovery
    fixture = fixtures[0]
    assert fixture.home_name == "milwaukee bucks"
    assert fixture.away_name == "minnesota timberwolves"
    assert fixture.source_payload["home_slug"] == "milwaukee-bucks"
    assert fixture.source_payload["away_slug"] == "minnesota-timberwolves"
    assert ("Milwaukee Bucks", "basketball") in sportscore.calls
    assert ("Minnesota Timberwolves", "basketball") in sportscore.calls

    snapshot, stats = provider.fetch_for_fixtures(fixtures, now=NOW)
    assert stats["events_identity_matched"] == 1
    assert snapshot.lookup(fixture) is not None


def test_live_observed_memphis_city_name_has_league_scoped_exact_alias():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    normalized, applied = provider._normalize_team(
        "Memphis", "ABD Amerika Basketbol Ligi"
    )
    assert normalized == "memphis grizzlies"
    assert applied is True
    unrelated, applied_elsewhere = provider._normalize_team("Memphis", "Another League")
    assert unrelated == "memphis"
    assert applied_elsewhere is False


def test_exact_team_search_extracts_slug_from_plural_teams_url():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    slug, ambiguous = provider._exact_team_search_slug(
        {
            "results": [{
                "type": "team",
                "name": "Milwaukee Bucks",
                "url": "https://sportscore.com/basketball/teams/milwaukee-bucks/",
            }]
        },
        "Milwaukee Bucks",
    )
    assert slug == "milwaukee-bucks"
    assert ambiguous is False


def test_exact_team_search_supports_plural_team_url_without_type_field():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    slug, ambiguous = provider._exact_team_search_slug(
        {
            "results": [{
                "name": "Milwaukee Bucks",
                "url": "https://sportscore.com/basketball/teams/milwaukee-bucks/",
            }]
        },
        "Milwaukee Bucks",
    )
    assert slug == "milwaukee-bucks"
    assert ambiguous is False


def test_unresolved_search_diagnostics_are_bounded_and_do_not_create_fixture():
    event = football_event()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}], football=[event])
    sportscore = FakeSportScoreSearch(responses={
        "Home": {"teams": [{"name": "Home FC", "slug": "home-fc"}]},
        "Away": {"teams": []},
    })
    fixtures, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert fixtures == []
    assert stats["search_results_unresolved"] == 2
    assert len(stats["unresolved_team_samples"]) == 2
    assert stats["unresolved_team_samples"][0]["candidate_names"] == ["Home FC"]
    assert stats["skipped_samples"][0]["home_slug_found"] is False
    assert stats["skipped_samples"][0]["away_slug_found"] is False


def test_remaining_live_team_aliases_are_exact_and_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    cases = [
        ("ABD Amerika Basketbol Ligi", "LA Clippers", "Los Angeles Clippers"),
        ("ABD Amerika Basketbol Ligi", "Golden State", "Golden State Warriors"),
        ("ABD Amerika Basketbol Ligi", "LA Lakers", "Los Angeles Lakers"),
        ("ABD Amerika Basketbol Ligi", "Denver", "Denver Nuggets"),
        ("ABD Amerika Basketbol Ligi", "Dallas", "Dallas Mavericks"),
        ("ABD Amerika Basketbol Ligi", "Boston", "Boston Celtics"),
        ("ABD Amerika Basketbol Ligi", "Portland", "Portland Trail Blazers"),
        ("ABD Amerika Basketbol Ligi", "Brooklyn", "Brooklyn Nets"),
        ("ABD Amerika Basketbol Ligi", "San Antonio", "San Antonio Spurs"),
        ("ABD Amerika Basketbol Ligi", "Phoenix", "Phoenix Suns"),
        ("Türkiye Kupası", "1461 Trabzon FK", "Hekimoglu Trabzon"),
        ("Türkiye Kupası", "Muş Spor Kulübü", "Musspor"),
        ("Türkiye Kupası", "Fatih Karagümrük", "Karagumruk"),
        ("Türkiye Kupası", "Rizespor", "Caykur Rizespor"),
        ("Euroleague", "BC Dubai", "Dubai"),
        ("Euroleague", "Panathinaikos", "Panathinaikos AKTOR B.C."),
        ("Euroleague", "Kızıl Yıldız", "Crvena Zvezda Belgrade"),
        ("Euroleague", "Baskonia", "Baskonia Vitoria"),
        ("Eurocup", "BC Siauliai", "Siauliai"),
        ("Eurocup", "Türk Telekom", "Turk Telekom"),
        ("Eurocup", "Tofaş", "Tofas Spor Kulübü"),
        ("Eurocup", "Tenerife", "Isla De Tenerife Canarias"),
        ("Eurocup", "Frankfurt", "Skyliners Frankfurt"),
        ("Eurocup", "U-BT Cluj-Napoca", "U-Mobitelco BT Cluj Napoca"),
        ("Şampiyonlar Ligi", "Galatasaray", "Galatasaray MCT Technic"),
    ]
    for competition, incoming, expected in cases:
        normalized, applied = provider._normalize_team(incoming, competition)
        assert normalized == provider._normalize(expected), (competition, incoming, normalized)
        assert applied is True, (competition, incoming)

    unchanged, applied = provider._normalize_team("Boston", "Another League")
    assert unchanged == "boston"
    assert applied is False
    unrelated_1461, applied_1461 = provider._normalize_team(
        "1461 Trabzon FK", "International Club Friendly"
    )
    assert unrelated_1461 == "1461 trabzon fk"
    assert applied_1461 is False
    unrelated_mus, applied_mus = provider._normalize_team(
        "Muş Spor Kulübü", "Another League"
    )
    assert unrelated_mus == "muş spor kulübü"
    assert applied_mus is False


def test_live_observed_turkish_cup_aliases_join_exact_iddaa_price():
    event = football_event(
        home="Fatih Karagümrük", away="Rizespor", competition_id=30
    )
    client = FakeIddaaClient(
        [{"i": 30, "n": "Türkiye Kupası", "si": "1"}],
        football=[event],
    )
    sportscore = FakeSportScoreSearch({
        "Karagumruk": "karagumruk",
        "Caykur Rizespor": "caykur-rizespor",
    })
    provider = IddaaComOddsProvider(client, clock=lambda: NOW)
    fixtures, discovery = provider.discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert len(fixtures) == 1, discovery
    fixture = fixtures[0]
    assert fixture.home_name == "karagumruk"
    assert fixture.away_name == "caykur rizespor"
    snapshot, matching = provider.fetch_for_fixtures(fixtures, now=NOW)
    assert matching["events_identity_matched"] == 1
    assert matching["fixtures_priced"] == 1
    assert snapshot.lookup(fixture)["home_win"] == 1.8


def test_remaining_observed_league_aliases_are_normalized():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    assert provider._normalize_competition("Turkish Cup") == provider._normalize("Türkiye Kupası")
    assert provider._normalize_competition("Basketball Champions League") == provider._normalize("Şampiyonlar Ligi")


def test_exact_iddaa_event_detail_markets_override_list_markets_and_persist_event_link():
    event = football_event()

    class DetailedFakeIddaaClient(FakeIddaaClient):
        def get_event_details(self, event_id):
            assert str(event_id) == "123"
            return {
                "i": 123,
                "mbc": 1,
                "m": [{
                    "t": 1, "st": 1,
                    "o": [
                        {"n": "1", "odd": 2.05},
                        {"n": "0", "odd": 3.25},
                        {"n": "2", "odd": 3.75},
                    ],
                }],
            }

    client = DetailedFakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}], football=[event]
    )
    fixture = make_fixture()
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.lookup(fixture)["home_win"] == 2.05
    assert stats["event_details_attempted"] == 1
    assert stats["event_details_succeeded"] == 1
    assert stats["event_details_markets_used"] == 1
    assert fixture.source_payload["iddaa_com"] == {
        "event_id": "123",
        "mbs": 1,
        "competition": "League",
        "home": "Home",
        "away": "Away",
        "kickoff": (NOW + timedelta(hours=2)).isoformat(),
    }


def test_iddaa_event_detail_mbs_conflict_blocks_prices():
    event = football_event()

    class ConflictingDetailClient(FakeIddaaClient):
        def get_event_details(self, event_id):
            return {"i": event_id, "mbc": 2, "m": event["m"]}

    client = ConflictingDetailClient(
        [{"i": 10, "n": "League", "si": "1"}], football=[event]
    )
    fixture = make_fixture()
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.lookup(fixture) is None
    assert stats["event_details_mbs_mismatch"] == 1


def test_iddaa_event_detail_failure_falls_back_only_to_same_exact_event_list_markets():
    event = football_event()

    class UnavailableDetailClient(FakeIddaaClient):
        def get_event_details(self, event_id):
            raise RuntimeError("detail endpoint unavailable")

    client = UnavailableDetailClient(
        [{"i": 10, "n": "League", "si": "1"}], football=[event]
    )
    fixture = make_fixture()
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["event_details_attempted"] == 1
    assert stats["event_details_failed"] == 1
    assert stats["event_details_succeeded"] == 0


def test_empty_iddaa_event_detail_markets_fall_back_to_matched_list_markets():
    event = football_event()

    class EmptyDetailClient(FakeIddaaClient):
        def get_event_details(self, event_id):
            return {"i": event_id, "mbc": 1, "m": []}

    client = EmptyDetailClient(
        [{"i": 10, "n": "League", "si": "1"}], football=[event]
    )
    fixture = make_fixture()
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [fixture], now=NOW
    )

    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert stats["event_details_succeeded"] == 0
    assert stats["event_details_failed"] == 0


def test_live_verified_turkish_cup_aliases_resolve_exact_sportscore_slugs():
    aliases = [
        ("Ankara Keçiörengücü", "Ankara Keciorengucu"),
        ("Sebat Spor Kulübü", "Sebat Genclikspor"),
        ("Beşiktaş", "Besiktas JK"),
        ("Eskişehirspor", "Eskisehirspor"),
        ("Gaziantep FK", "Gaziantep Futbol Kulübü"),
        ("Çorum FK", "Corum Belediyespor"),
        ("Balıkesirspor", "Balikesirspor"),
        ("Göztepe", "Goztepe"),
    ]
    for raw_name, canonical_name in aliases:
        event = football_event(home=raw_name, away="Kocaelispor")
        client = FakeIddaaClient(
            [{"i": 10, "n": "Türkiye Kupası", "si": "1"}],
            football=[event],
        )
        search = FakeSportScoreSearch({
            canonical_name: "canonical-home-slug",
            "Kocaelispor": "kocaelispor",
        })
        fixtures, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
            search, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
        )
        assert len(fixtures) == 1, (raw_name, stats)
        assert fixtures[0].source_payload["home_slug"] == "canonical-home-slug"
        assert fixtures[0].source_payload["iddaa_home_name"] == raw_name
        assert stats["team_aliases_applied"] == 1

def test_live_verified_competition_aliases_allow_only_exact_team_and_kickoff_join():
    aliases = [
        ("English Football League Championship", "İngiltere Championship"),
        ("Italian Serie B", "İtalya Serie B"),
        ("English National League", "İngiltere Ulusal Lig"),
        ("Iraq Stars League", "Irak Ligi"),
        ("Egyptian Division 2", "Mısır 2. LİG"),
        ("English Northern Premier League", "Amatör İngiltere Kuzey Ligi"),
        ("English Isthmian Premier League", "İngiltere Isthmian Ligi"),
        ("Ligue Nationale de Basket Pro A", "Fransa Pro A"),
        ("Basketball Bundesliga", "Almanya Basketbol Ligi"),
    ]
    for sportscore_competition, iddaa_competition in aliases:
        fixture = make_fixture(competition=sportscore_competition)
        client = FakeIddaaClient(
            [{"i": 10, "n": iddaa_competition, "si": "1"}],
            football=[football_event()],
        )
        snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
            [fixture], now=NOW,
        )
        assert snapshot.lookup(fixture)["home_win"] == 1.8, sportscore_competition
        assert stats["fixtures_priced"] == 1, sportscore_competition

def test_live_probe_verified_mbs_one_aliases_resolve_exact_teams_competition_and_prices():
    cases = [
        {
            "sportscore_competition": "Belgian Pro League",
            "iddaa_competition": "Belçika Pro Lig",
            "fixture_home": "Anderlecht",
            "fixture_away": "Sint-Truidense",
            "iddaa_home": "Anderlecht",
            "iddaa_away": "St. Truidense",
        },
        {
            "sportscore_competition": "Indonesian Super League",
            "iddaa_competition": "Endonezya 1. Lig",
            "fixture_home": "Borneo FC",
            "fixture_away": "Madura United",
            "iddaa_home": "Pusamania Borneo",
            "iddaa_away": "Madura Utd.",
        },
        {
            "sportscore_competition": "Belgian Pro League",
            "iddaa_competition": "Belçika Pro Lig",
            "fixture_home": "Racing Genk",
            "fixture_away": "KVSK Lommel",
            "iddaa_home": "KRC Genk",
            "iddaa_away": "Lommel SK",
        },
        {
            "sportscore_competition": "Scottish Premiership",
            "iddaa_competition": "İskoçya Premier Ligi",
            "fixture_home": "Heart of Midlothian F.C.",
            "fixture_away": "Hibernian F.C.",
            "iddaa_home": "Hearts",
            "iddaa_away": "Hibernian",
        },
    ]

    for index, case in enumerate(cases, start=1):
        event = football_event(
            home=case["iddaa_home"],
            away=case["iddaa_away"],
        )
        event["i"] = 9000 + index
        client = FakeIddaaClient(
            [{"i": 10, "n": case["iddaa_competition"], "si": "1"}],
            football=[event],
        )
        fixture = Fixture(
            "football",
            case["fixture_home"],
            case["fixture_away"],
            case["sportscore_competition"],
            NOW + timedelta(hours=2),
            "SportScore",
            f"live-alias-{index}",
        )
        snapshot, stats = IddaaComOddsProvider(
            client, clock=lambda: NOW
        ).fetch_for_fixtures([fixture], now=NOW)
        prices = snapshot.lookup(fixture)
        assert prices is not None, (case, stats)
        assert prices["home_win"] == 1.8
        assert stats["events_identity_matched"] == 1
        assert stats["fixtures_priced"] == 1

def test_live_probe_verified_scoped_alias_registry_is_exact_and_league_bound():
    provider = IddaaComOddsProvider(object())
    aliases = {
        "İngiltere Championship": {
            "Bolton": "Bolton Wanderers",
        },
        "İtalya Serie B": {
            "FC Sudtirol": "SudTirol",
            "Carrarese Calcio 1908": "Carrarese",
            "SS Arezzo": "Arezzo",
            "LR Vicenza Virtus": "Vicenza",
            "Mantova 1911": "Mantova",
            "Virtus Entella": "ACD Virtus Entella",
            "US Palermo": "Palermo",
            "Modena FC": "Modena",
            "US Catanzaro 1929": "Catanzaro",
        },
        "Irak Ligi": {
            "AL Zawraa": "Al Zawraa SC",
            "Karbalaa": "Karbala'a",
            "Gas Alshimal": "Ghaz Al Shamal",
            "AL Naft": "Al-Naft SC",
            "AL Shorta Baghdad": "Al Shorta",
        },
        "İngiltere Ulusal Lig": {
            "Aldershot": "Aldershot Town",
        },
        "İngiltere Isthmian Ligi": {
            "Aveley FC": "Aveley",
            "Cheshunt FC": "Cheshunt",
            "Maldon & Tiptree FC": "Maldon Tiptree",
            "AFC Whyteleafe": "Whyteleafe",
            "Carshalton": "Carshalton Athletic FC",
            "Welling Utd": "Welling United",
            "Dulwich": "Dulwich Hamlet",
            "Three Bridges": "Three Bridges FC",
            "Burgess Hill": "Burgess Hill Town",
            "Wingate&Finc": "Wingate  Finchley",
        },
        "Mısır 2. LİG": {
            "Mega Sport Belqas": "Belqas",
            "El Mansurah": "El Mansoura",
            "El Daklyeh": "El Dakhlia SC",
            "Dayrout": "Dayrot",
            "EL Terasanah": "Tersana SC",
            "Farco FC": "Pharco",
        },
        "Fransa Pro A": {
            "Boulazac Dord": "Boulazac",
            "Asvel Villeurbanne": "Lyon-Villeurbanne",
            "Roanne Chorale": "Chorale Roanne",
            "Elan Chalon": "Chalon/Saône",
            "Gravelines": "Gravelines-Dunkerque",
            "Pau Orthez": "ÉB Pau-Orthez",
            "Sluc Nancy Basket": "Nancy",
        },
        "Almanya Basketbol Ligi": {
            "Telekom Bonn": "Telekom Baskets Bonn",
            "Mitteldeutscher": "Mitteldeutscher BC",
            "Niners Chemnitz": "Chemcats Chemnitz",
            "Bayern Münih": "Bayern Munchen",
            "Braunschweig": "Basketball Braunschweig",
        },
        "Tayland 1.Lig": {
            "Chiangrai Ut": "Chiangrai United",
            "Prachuap FC": "PT Prachuap FC",
            "Ayutthaya Ut": "Ayutthaya United",
            "Uthai Thani FC": "Uthai Thani Forest",
            "BG Pathum United FC": "BG Pathum United",
            "Lamphun Warrior": "Lamphun Warriors",
            "Sisaket United FC": "Sisaket United",
            "Pattani FC": "Pattani",
            "Ratchaburi": "Ratchaburi FC",
        },
        "Çin CBA": {
            "Shanxi Loongs": "Shanxi Loongs Fenjiu",
        },
        "Endonezya 1. Lig": {
            "Garuda Yaksa": "Garudayaksa FC",
            "Farmel FC": "Adhyaksa FC Banten",
        },
    }

    for competition, teams in aliases.items():
        for source, expected in teams.items():
            normalized, applied = provider._normalize_team(source, competition)
            assert normalized == provider._normalize(expected), (
                competition, source, expected, normalized
            )
            assert applied is True
            # The same short name must not be rewritten in an unrelated league.
            if competition != "Irak Ligi":
                unrelated, unrelated_applied = provider._normalize_team(
                    source, "Unrelated Competition"
                )
                assert unrelated == provider._normalize(source)
                assert unrelated_applied is False





def test_live_probe_december_27_aliases_are_exact_and_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    aliases = {
        "Suudi Arabistan 1. Lig": {
            "AL Tai": "Al-Tai",
            "AL Jandal": "Al-Jandal",
            "AL Ula": "Al Ula FC",
            "AL Anwar": "Al-Anwar Club",
            "AL Raed FC": "Al-Raed SFC",
        },
        "İngiltere Ulusal Lig": {
            "Scunthorpe": "Scunthorpe United",
            "Carlisle": "Carlisle United",
            "Hartlepool": "Hartlepool United",
            "Southend": "Southend United",
        },
        "İngiltere Amatör Konferans Ligi Kuzey": {
            "Hednesford": "Hednesford Town",
            "Chorley": "Chorley FC",
            "Telford United": "AFC Telford United",
            "Macclesfield FC": "Macclesfield Town",
        },
        "Portekiz 2. Lig": {
            "Sporting Farense": "SC Farense",
            "Portimonense": "Portimonense SC",
        },
        "Çin CBA": {
            "Sichuan Blue Whales": "Sichuan Jinqiang Blue Whales",
            "Beijing Ducks": "Beijing Shougang Ducks",
        },
    }
    for competition, teams in aliases.items():
        for source, expected in teams.items():
            normalized, applied = provider._normalize_team(source, competition)
            assert normalized == provider._normalize(expected), (
                competition, source, expected, normalized
            )
            assert applied is True
            unrelated, unrelated_applied = provider._normalize_team(
                source, "Unrelated Competition"
            )
            assert unrelated == provider._normalize(source)
            assert unrelated_applied is False


def test_live_probe_december_27_exact_alias_pairs_price_only_their_fixture():
    cases = [
        ("Suudi Arabistan 1. Lig", "Saudi Arabia Division 1",
         "AL Tai", "AL Jeel", "Al-Tai", "Al Jeel"),
        ("Suudi Arabistan 1. Lig", "Saudi Arabia Division 1",
         "AL Jandal", "AL Ula", "Al-Jandal", "Al Ula FC"),
        ("Suudi Arabistan 1. Lig", "Saudi Arabia Division 1",
         "AL Anwar", "AL Raed FC", "Al-Anwar Club", "Al-Raed SFC"),
        ("İngiltere Ulusal Lig", "English National League",
         "Halifax Town", "Scunthorpe", "Halifax Town", "Scunthorpe United"),
        ("İngiltere Ulusal Lig", "English National League",
         "Carlisle", "Hartlepool", "Carlisle United", "Hartlepool United"),
        ("İngiltere Ulusal Lig", "English National League",
         "Sutton United", "Southend", "Sutton United", "Southend United"),
        ("İngiltere Amatör Konferans Ligi Kuzey", "ENG National League North",
         "Hednesford", "Chorley", "Hednesford Town", "Chorley FC"),
        ("İngiltere Amatör Konferans Ligi Kuzey", "ENG National League North",
         "Telford United", "Macclesfield FC", "AFC Telford United", "Macclesfield Town"),
        ("Portekiz 2. Lig", "Liga Portugal 2",
         "Sporting Farense", "Portimonense", "SC Farense", "Portimonense SC"),
    ]
    for index, (iddaa_comp, sportscore_comp, iddaa_home, iddaa_away,
                fixture_home, fixture_away) in enumerate(cases, start=1):
        event = football_event(
            mbs=1, home=iddaa_home, away=iddaa_away, competition_id=10
        )
        event["i"] = 14000 + index
        client = FakeIddaaClient(
            [{"i": 10, "n": iddaa_comp, "si": "1"}], football=[event]
        )
        fixture = Fixture(
            "football", fixture_home, fixture_away, sportscore_comp,
            NOW + timedelta(hours=2), "SportScore",
            f"dec27-scoped-alias-{index}",
        )
        snapshot, stats = IddaaComOddsProvider(
            client, clock=lambda: NOW
        ).fetch_for_fixtures([fixture], now=NOW)
        assert snapshot.lookup(fixture) is not None, (
            iddaa_comp, iddaa_home, iddaa_away, stats
        )
        assert snapshot.mbs_for(fixture) == 1
        assert stats["events_identity_matched"] == 1
        assert stats["fixtures_priced"] == 1


def test_live_probe_december_27_cba_aliases_price_exact_basketball_fixture():
    fixture = Fixture(
        "basketball",
        "Sichuan Jinqiang Blue Whales",
        "Beijing Shougang Ducks",
        "Chinese Basketball Association",
        NOW + timedelta(hours=2),
        "SportScore",
        "dec27-cba-scoped-alias",
    )
    event = {
        "i": 15001,
        "d": fixture.kickoff.timestamp(),
        "ci": 20,
        "hn": "Sichuan Blue Whales",
        "an": "Beijing Ducks",
        "mbc": 1,
        "m": [
            {
                "t": 1,
                "st": 2,
                "o": [{"n": "1", "odd": 1.8}, {"n": "2", "odd": 2.0}],
            }
        ],
    }
    client = FakeIddaaClient(
        [{"i": 20, "n": "Çin CBA", "si": "2"}], basketball=[event]
    )
    snapshot, stats = IddaaComOddsProvider(
        client, clock=lambda: NOW
    ).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) == {"home_win": 1.8, "away_win": 2.0}
    assert snapshot.mbs_for(fixture) == 1
    assert stats["events_identity_matched"] == 1
    assert stats["fixtures_priced"] == 1


def test_live_verified_december_26_alias_pairs_price_only_exact_football_fixtures():
    cases = [
        {
            "sportscore_competition": "Thai League 1",
            "iddaa_competition": "Tayland 1.Lig",
            "fixture_home": "Chiangrai United",
            "fixture_away": "Rayong FC",
            "iddaa_home": "Chiangrai Ut",
            "iddaa_away": "Rayong FC",
            "mbs": 2,
        },
        {
            "sportscore_competition": "Indonesian Super League",
            "iddaa_competition": "Endonezya 1. Lig",
            "fixture_home": "Garudayaksa FC",
            "fixture_away": "Adhyaksa FC Banten",
            "iddaa_home": "Garuda Yaksa",
            "iddaa_away": "Farmel FC",
            "mbs": 1,
        },
        {
            "sportscore_competition": "Thai League 2",
            "iddaa_competition": "Tayland 2.Lig",
            "fixture_home": "Songkhla FC",
            "fixture_away": "Kasetsart FC",
            "iddaa_home": "Songkhla FC",
            "iddaa_away": "Kasetsart FC",
            "mbs": 1,
        },
    ]
    for index, case in enumerate(cases, start=1):
        event = football_event(
            mbs=case["mbs"],
            home=case["iddaa_home"],
            away=case["iddaa_away"],
        )
        event["i"] = 12000 + index
        client = FakeIddaaClient(
            [{"i": 10, "n": case["iddaa_competition"], "si": "1"}],
            football=[event],
        )
        fixture = Fixture(
            "football",
            case["fixture_home"],
            case["fixture_away"],
            case["sportscore_competition"],
            NOW + timedelta(hours=2),
            "SportScore",
            f"dec26-live-alias-{index}",
        )
        snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
            [fixture], now=NOW
        )
        assert snapshot.lookup(fixture) is not None, (case, stats)
        assert snapshot.mbs_for(fixture) == case["mbs"]
        assert stats["events_identity_matched"] == 1
        assert stats["fixtures_priced"] == 1


def test_direct_prices_support_verified_mbs_two_and_preserve_its_coupon_requirement():
    fixture = make_fixture()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[football_event(mbs=2)])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture)["home_win"] == 1.8
    assert snapshot.mbs_for(fixture) == 2
    assert snapshot.mbs_one_verified is False
    assert stats["events_mbs_two"] == 1
    assert stats["events_identity_matched"] == 1
    assert stats["mbs_two_identity_match_rate"] == 1.0
    assert stats["mbs_two_priced_rate"] == 1.0
    assert stats["mbs_one_identity_match_rate"] == 0.0


def test_unknown_mbs_is_not_priced_even_when_fixture_identity_matches():
    fixture = make_fixture()
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}],
                             football=[football_event(mbs=3)])
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures([fixture], now=NOW)
    assert snapshot.lookup(fixture) is None
    assert snapshot.mbs_for(fixture) is None
    assert stats["events_mbs_not_one_identity_matched"] == 1


def test_supplemental_fixture_discovery_includes_mbs_two_and_preserves_value():
    event = football_event(mbs=2)
    client = FakeIddaaClient([{"i": 10, "n": "League", "si": "1"}], football=[event])
    sportscore = FakeSportScoreSearch({"Home": "home-canonical", "Away": "away-canonical"})
    fixtures, stats = IddaaComOddsProvider(client, clock=lambda: NOW).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )
    assert len(fixtures) == 1
    assert fixtures[0].source_payload["mbc"] == 2
    assert stats["supplemental_fixtures_created"] == 1


def test_live_audit_reports_supported_and_unsupported_market_families():
    event = football_event()
    event["m"].append({
        "t": 2,
        "st": 999,
        "sov": "1.5",
        "o": [{"n": "1", "odd": 1.9}, {"n": "2", "odd": 1.9}],
    })
    client = FakeIddaaClient(
        [{"i": 10, "n": "League", "si": "1"}],
        football=[event],
    )
    snapshot, stats = IddaaComOddsProvider(client, clock=lambda: NOW).fetch_for_fixtures(
        [make_fixture()], now=NOW
    )

    assert snapshot.lookup(make_fixture()) is not None
    assert stats["market_type_counts"]["football:1:1"] == 1
    assert stats["market_type_counts"]["football:2:999"] == 1
    assert stats["unsupported_market_type_counts"] == {"football:2:999": 1}
    assert stats["supported_market_blocks_seen"] == 4
    assert stats["mapped_market_key_counts"]["football:home_win"] == 1
    assert stats["mapped_market_key_counts"]["football:double_chance_1x"] == 1


def test_boolean_market_codes_are_not_treated_as_integer_contract_codes():
    fixture = make_fixture()
    event = {
        "m": [
            {
                "t": True,
                "st": 1,
                "o": [
                    {"n": "1", "odd": 1.8},
                    {"n": "0", "odd": 3.4},
                    {"n": "2", "odd": 4.2},
                ],
            },
            {
                "t": 1,
                "st": True,
                "o": [
                    {"n": "1", "odd": 1.8},
                    {"n": "0", "odd": 3.4},
                    {"n": "2", "odd": 4.2},
                ],
            },
        ]
    }

    assert IddaaComOddsProvider._market_prices(fixture, event) == {}




def test_maps_only_catalog_verified_full_match_goal_bands_team_totals_and_parity():
    event = football_event()
    event["m"].extend([
        {
            "t": 2, "st": 4,
            "o": [
                {"n": "0-1 gol", "odd": 2.1},
                {"n": "2-3 gol", "odd": 1.8},
                {"n": "4-5 gol", "odd": 4.2},
            ],
        },
        {
            "t": 2, "st": 603, "sov": "0.5",
            "o": [{"n": "Alt", "odd": 1.9}, {"n": "Üst", "odd": 1.8}],
        },
        {
            "t": 2, "st": 604, "sov": "1.5",
            "o": [{"n": "Alt", "odd": 1.7}, {"n": "Üst", "odd": 2.0}],
        },
        {
            "t": 2, "st": 91,
            "o": [{"n": "Tek", "odd": 1.9}, {"n": "Çift", "odd": 1.9}],
        },
        # 1st-half totals are intentionally unsupported by the full-match model.
        {
            "t": 2, "st": 60, "sov": "0.5",
            "o": [{"n": "Alt", "odd": 1.9}, {"n": "Üst", "odd": 1.8}],
        },
    ])

    prices = IddaaComOddsProvider._market_prices(make_fixture(), event)

    assert prices["total_goals_range_0_1"] == 2.1
    assert prices["total_goals_range_2_3"] == 1.8
    assert prices["total_goals_range_4_5"] == 4.2
    assert prices["home_goals_under_0_5"] == 1.9
    assert prices["home_goals_over_0_5"] == 1.8
    assert prices["away_goals_under_1_5"] == 1.7
    assert prices["away_goals_over_1_5"] == 2.0
    assert prices["total_goals_odd"] == 1.9
    assert prices["total_goals_even"] == 1.9
    assert "under_0_5" not in prices

class _FakeIddaaHttpResponse:
    def __init__(self, payload, last_modified=None, headers=None):
        self.status_code = 200
        self.headers = (
            {"Last-Modified": last_modified}
            if last_modified is not None else {}
        )
        self.headers.update(headers or {})
        self._payload = payload
        self.closed = False

    def json(self):
        return self._payload

    def close(self):
        self.closed = True


class _FakeIddaaHttpSession:
    def __init__(self, responses):
        self.headers = {}
        self.responses = list(responses)

    def get(self, *args, **kwargs):
        return self.responses.pop(0)


def test_iddaa_client_requires_last_modified_for_every_price_response():
    valid = "Sun, 27 Dec 2026 19:00:00 GMT"
    session = _FakeIddaaHttpSession([
        _FakeIddaaHttpResponse({"isSuccess": True, "data": {"events": []}}, valid),
        _FakeIddaaHttpResponse({"isSuccess": True, "data": {"i": "123", "m": []}}),
    ])
    client = IddaaComClient(session=session, max_retries=0)
    client.get_events(1)
    client.get_event_details("123")
    evidence = client.source_timestamp_evidence()

    assert evidence["verified"] is False
    assert evidence["observation_count"] == 2
    assert evidence["missing_count"] == 1
    assert evidence["source_updated_at"] is None


def test_iddaa_http_cache_headers_are_diagnostic_only_without_last_modified():
    headers = {
        "Date": "Sun, 27 Dec 2026 19:05:00 GMT",
        "Age": "12",
        "Cache-Control": "public, max-age=60",
        "ETag": '"odds-feed-v12"',
        "Expires": "Sun, 27 Dec 2026 19:06:00 GMT",
    }
    session = _FakeIddaaHttpSession([
        _FakeIddaaHttpResponse(
            {"isSuccess": True, "data": {"events": []}},
            headers=headers,
        ),
        _FakeIddaaHttpResponse(
            {"isSuccess": True, "data": {"i": "123", "m": []}},
            headers=headers,
        ),
    ])
    client = IddaaComClient(session=session, max_retries=0)
    client.get_events(1)
    client.get_event_details("123")
    evidence = client.source_timestamp_evidence()

    # Date/Age/Cache-Control/ETag/Expires describe the HTTP response/cache.
    # None is a substitute for the bookmaker's odds-resource Last-Modified.
    assert evidence["verified"] is False
    assert evidence["source_updated_at"] is None
    assert evidence["missing_count"] == 2
    assert evidence["http_date_observation_count"] == 2
    assert evidence["http_age_observation_count"] == 2
    assert evidence["http_age_seconds_max"] == 12
    assert evidence["http_cache_control_observation_count"] == 2
    assert evidence["http_cache_control_values"] == ["public, max-age=60"]
    assert evidence["http_etag_observation_count"] == 2
    assert evidence["http_expires_observation_count"] == 2


def test_iddaa_payload_timestamp_fields_are_reported_but_not_trusted_as_freshness():
    events_payload = {
        "isSuccess": True,
        "data": {
            "events": [{
                "i": "123",
                "d": 1798398000,
                "mbc": 1,
                "updatedAt": "2026-12-27T19:00:00+00:00",
                "m": [{
                    "t": 1,
                    "st": 1,
                    "marketUpdatedAt": "2026-12-27T19:01:00+00:00",
                    "o": [{
                        "n": "1",
                        "odd": 1.85,
                        "updatedAt": "2026-12-27T19:00:30+00:00",
                    }],
                }],
            }]
        },
    }
    details_payload = {
        "isSuccess": True,
        "data": {
            "i": "123",
            "lastModified": "2026-12-27T19:02:00+00:00",
            "m": [{
                "t": 1,
                "st": 1,
                "updateTime": 1798398120,
                "o": [{
                    "n": "1",
                    "odd": 1.90,
                    "oddsUpdatedAt": 1798398090,
                }],
            }],
        },
    }
    session = _FakeIddaaHttpSession([
        _FakeIddaaHttpResponse(events_payload),
        _FakeIddaaHttpResponse(details_payload),
    ])
    client = IddaaComClient(session=session, max_retries=0)

    client.get_events(1)
    client.get_event_details("123")
    evidence = client.source_timestamp_evidence()

    assert evidence["verified"] is False
    assert evidence["source_updated_at"] is None
    assert evidence["payload_schema_observations"] == {
        "event": 1,
        "event_detail": 1,
        "market": 2,
        "outcome": 2,
    }
    assert evidence["timestamp_candidate_field_types"] == {
        "event.updatedAt": {"str": 1},
        "event_detail.lastModified": {"str": 1},
        "market.marketUpdatedAt": {"str": 1},
        "market.updateTime": {"int": 1},
        "outcome.oddsUpdatedAt": {"int": 1},
        "outcome.updatedAt": {"str": 1},
    }


def test_iddaa_client_uses_oldest_last_modified_across_price_responses():
    session = _FakeIddaaHttpSession([
        _FakeIddaaHttpResponse(
            {"isSuccess": True, "data": {"events": []}},
            "Sun, 27 Dec 2026 19:00:00 GMT",
        ),
        _FakeIddaaHttpResponse(
            {"isSuccess": True, "data": {"i": "123", "m": []}},
            "Sun, 27 Dec 2026 19:04:00 GMT",
        ),
    ])
    client = IddaaComClient(session=session, max_retries=0)
    client.get_events(1)
    client.get_event_details("123")
    evidence = client.source_timestamp_evidence()

    assert evidence["verified"] is True
    assert evidence["observation_count"] == 2
    assert evidence["missing_count"] == 0
    assert evidence["source"] == "HTTP Last-Modified"
    assert evidence["source_updated_at"] == "2026-12-27T19:00:00+00:00"



def test_december_30_scottish_and_northern_irish_aliases_are_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)

    pairs = [
        ("İskoçya Premier Ligi", "Rangers", "Rangers F.C."),
        ("İskoçya Premier Ligi", "Dundee", "Dundee F.C."),
        ("İskoçya Premier Ligi", "Dundee Utd", "Dundee United"),
        ("İskoçya Premier Ligi", "St Johnstone", "St Johnstone F.C."),
        ("İskoçya Premier Ligi", "Aberdeen", "Aberdeen F.C."),
        ("İskoçya Premier Ligi", "Motherwell", "Motherwell F.C."),
        ("İskoçya Premier Ligi", "Kilmarnock", "Kilmarnock F.C."),
        ("İskoçya Premier Ligi", "Celtic", "Celtic FC"),
        ("Kuzey İrlanda Premiership", "Glentoran", "Glentoran FC"),
        ("Kuzey İrlanda Premiership", "Carrick Rang", "Carrick Rangers FC"),
    ]
    for competition, source, expected in pairs:
        normalized, aliased = provider._normalize_team(source, competition)
        assert aliased is True
        assert normalized == provider._normalize(expected)
        assert provider._normalize_team(source, "unrelated competition") == (
            provider._normalize(source), False
        )


def test_december_30_scottish_aliases_resolve_exact_sportscore_slugs():
    event = football_event(home="Rangers", away="Dundee")
    client = FakeIddaaClient(
        [{"i": 10, "n": "İskoçya Premier Ligi", "si": "1"}],
        football=[event],
    )
    sportscore = FakeSportScoreSearch(responses={
        "Rangers F.C.": {"teams": [{"name": "Rangers F.C.", "slug": "rangers"}]},
        "Dundee F.C.": {"teams": [{"name": "Dundee F.C.", "slug": "dundee"}]},
    })

    fixtures, stats = IddaaComOddsProvider(
        client, clock=lambda: NOW
    ).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )

    assert len(fixtures) == 1
    assert fixtures[0].home_name == "rangers f.c."
    assert fixtures[0].away_name == "dundee f.c."
    assert fixtures[0].source_payload["home_slug"] == "rangers"
    assert fixtures[0].source_payload["away_slug"] == "dundee"
    assert stats["team_aliases_applied"] == 2
    assert sportscore.calls == [
        ("Rangers F.C.", "football"),
        ("Dundee F.C.", "football"),
    ]


def test_december_30_same_kickoff_league_and_team_aliases_are_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)

    league_pairs = [
        ("Northern Ireland Football League Championship", "Kuzey İrlanda Championship 1"),
        ("Portuguese Primeira Liga", "Portekiz Premier Lig"),
        ("Egyptian Scores Cup", "Mısır Kupası"),
    ]
    for source, expected in league_pairs:
        assert provider._normalize_competition(source) == provider._normalize(expected)

    team_pairs = [
        ("Ürdün Pro Ligi", "Doqarah FC", "Dogra FC"),
        ("Ürdün Pro Ligi", "Ramtha SC", "Al-Ramtha SC"),
        ("Jamaika Premier Lig", "Arnett Gardens FC", "Arnett Gardens"),
        ("Jamaika Premier Lig", "Montego Bay United", "Montego Bay Utd"),
        ("Jamaika Premier Lig", "Mount Pleasant FC", "Mount Pleasant FA"),
        ("Kuzey İrlanda Championship 1", "Ards", "Ards FC"),
        ("Kuzey İrlanda Championship 1", "Ballinamallard United FC", "Ballinamallard United"),
        ("Kuzey İrlanda Championship 1", "Strabane Athletic FC", "Strabane Athletic"),
        ("Kuzey İrlanda Championship 1", "Warrenpoint", "Warrenpoint Town"),
        ("Portekiz 2. Lig", "Lusitania", "Lusitania FC"),
        ("Mısır Kupası", "National Bank of Egypt SC", "Bank El Ahly"),
        ("Fas Premier Ligi", "Hassan Jdidi", "DHJ Difaa Hassani Jadidi"),
        ("Fas Premier Ligi", "Mas Maghrib A Fes", "Maghreb Fez"),
        ("Fas Premier Ligi", "RSB Berkane", "Renaissance de Berkane"),
    ]
    for competition, source, expected in team_pairs:
        normalized, aliased = provider._normalize_team(source, competition)
        assert aliased is True
        assert normalized == provider._normalize(expected)
        assert provider._normalize_team(source, "unrelated competition") == (
            provider._normalize(source), False
        )


def test_december_30_portuguese_iddaa_event_resolves_exact_scoped_team_search_slugs():
    event = football_event(home="Lusitania", away="Uniao Leiria")
    client = FakeIddaaClient(
        [{"i": 10, "n": "Portekiz 2. Lig", "si": "1"}],
        football=[event],
    )
    sportscore = FakeSportScoreSearch(responses={
        "Lusitania FC": {"teams": [{"name": "Lusitania FC", "slug": "lusitania-fc"}]},
        "Uniao Leiria": {"teams": [{"name": "Uniao Leiria", "slug": "uniao-leiria"}]},
    })

    fixtures, stats = IddaaComOddsProvider(
        client, clock=lambda: NOW
    ).discover_mbs_one_fixtures(
        sportscore, [], now=NOW, start_date=NOW.date(), end_date=NOW.date(),
    )

    assert len(fixtures) == 1
    assert fixtures[0].home_name == "lusitania fc"
    assert fixtures[0].away_name == "uniao leiria"
    assert fixtures[0].source_payload["home_slug"] == "lusitania-fc"
    assert fixtures[0].source_payload["away_slug"] == "uniao-leiria"
    assert stats["team_aliases_applied"] == 1



def test_december_31_exact_first_team_aliases_are_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    cases = [
        ("İngiltere Premier Lig", "Tottenham", "Tottenham Hotspur"),
        ("İngiltere 2. Lig", "Northampton", "Northampton Town"),
        ("İspanya La Liga 2", "Mallorca", "RCD Mallorca"),
        ("İspanya La Liga 2", "S.Gijon", "Sporting Gijon"),
        ("İspanya La Liga 2", "Las Palmas", "UD Las Palmas"),
        ("Suudi Arabistan Pro Lig", "Abha Club", "Abha"),
        ("Suudi Arabistan Pro Lig", "AL Fateh SC", "Al Fateh"),
        ("İtalya Serie A", "AC Monza", "Monza"),
        ("Fransa Ligue 2", "Nantes", "FC Nantes"),
        ("Fransa Ligue 2", "Rodez AF", "Rodez Aveyron"),
        ("Fransa Ligue 2", "Red Star FC", "Red Star FC 93"),
        ("Fransa Ligue 1", "Monaco", "AS Monaco"),
        ("Fransa Ligue 1", "Nice", "OGC Nice"),
        ("İngiltere 2. Lig", "Fleetwood", "Fleetwood Town"),
        ("İngiltere 2. Lig", "Tranmere", "Tranmere Rovers"),
        ("İngiltere 2. Lig", "Colchester", "Colchester United"),
        ("İngiltere 2. Lig", "Shrewsbury", "Shrewsbury Town"),
        ("İngiltere 2. Lig", "Newport", "Newport County"),
        ("İngiltere 1. Lig", "Wycombe", "Wycombe Wanderers"),
        ("İngiltere 1. Lig", "Oxford", "Oxford United"),
        ("İngiltere 1. Lig", "Bradford", "Bradford City"),
        ("İngiltere 1. Lig", "Wimbledon", "AFC Wimbledon"),
        ("İngiltere 1. Lig", "Peterborough", "Peterborough United"),
        ("Fransa Ligue 2", "Pau", "Pau FC"),
        ("İngiltere Premier Lig", "Bournemouth", "Bournemouth AFC"),
        ("İspanya La Liga", "Valencia", "Valencia CF"),
        ("İspanya La Liga", "Santander", "Racing Santander"),
        ("Kuzey İrlanda Premiership", "Portadown FC", "Portadown"),
        ("İspanya La Liga 2", "Cadiz", "Cadiz CF"),
        ("İspanya La Liga 2", "Albacete", "Albacete Balompié SAD"),
        ("İspanya La Liga", "Villarreal", "Villarreal CF"),
        ("İspanya La Liga", "Sevilla", "Sevilla FC"),
        ("İspanya La Liga 2", "Granada", "Granada CF"),
        ("İspanya La Liga 2", "Girona", "Girona FC"),
        ("İspanya La Liga", "Vallecano", "Rayo Vallecano"),
        ("İspanya La Liga", "Malaga CF", "Malaga"),
    ]
    for competition, incoming, expected in cases:
        normalized, applied = provider._normalize_team(incoming, competition)
        assert normalized == provider._normalize(expected), (
            competition, incoming, normalized, expected
        )
        assert applied is True, (competition, incoming)

    unchanged, applied = provider._normalize_team("Tottenham", "Another League")
    assert unchanged == "tottenham"
    assert applied is False


def test_december_31_round_two_exact_senior_team_aliases_are_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    cases = [
        ("Katar Emir Kupası", "Al Mesaimeer", "Al Mesaimeer Club"),
        ("Katar Emir Kupası", "AL Waab", "Al Waab SC"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Sharjah FC", "Al-Sharjah"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Ajman Club", "Ajman"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Al-Wasl FC", "Al-Wasl SC"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Al-Nasr Dubai SC", "Al-Nasr Dubai"),
        ("Birleşik Arap Emirlikleri Gulf Ligi", "AL Ain FC", "Al-Ain FC"),
        ("İspanya La Liga", "Elche", "Elche CF"),
        ("İspanya La Liga", "Espanyol", "RCD Espanyol de Barcelona"),
        ("İspanya La Liga", "Osasuna", "CA Osasuna"),
        ("Mısır Premier Lig", "Zamalek", "Zamalek SC"),
        ("Mısır Premier Lig", "Wadi Degla", "Wadi Degla SC"),
        ("Avustralya A-Ligi", "Wellington P", "Wellington Phoenix"),
        ("Fransa Ligue 2", "Reims", "Stade DE Reims"),
        ("Fransa Ligue 2", "Stade Laval", "Stade Lavallois MFC"),
        ("Fransa Ligue 2", "Annecy FC", "FC Annecy"),
        ("İspanya La Liga", "Celta Vigo", "RC Celta"),
        ("İspanya La Liga", "Deportivo La Coruna", "RC Deportivo"),
        ("İtalya Serie A", "Inter", "Inter Milan"),
        ("İngiltere 1. Lig", "Mansfield", "Mansfield Town"),
        ("Fransa Ligue 2", "Dunkerque", "USL Dunkerque"),
        ("Mısır Premier Lig", "Modern Sport Club", "Modern Sport FC"),
        ("Suudi Arabistan Pro Lig", "Neom SC", "NEOM Sports Club"),
        ("Fransa Ligue 1", "Brest", "Stade Brestois 29"),
    ]
    for competition, incoming, expected in cases:
        normalized, applied = provider._normalize_team(incoming, competition)
        assert normalized == provider._normalize(expected), (
            competition, incoming, normalized, expected
        )
        assert applied is True, (competition, incoming)

    unchanged, applied = provider._normalize_team("Inter", "Another League")
    assert unchanged == "inter"
    assert applied is False


def test_december_31_exact_competition_label_aliases_are_normalized():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    cases = [
        ("Italian Serie C", "İtalya Serie C"),
        ("Welsh Cymru Championship", "Galler Championship"),
        ("Spanish Primera División RFEF", "İspanya Primera RFEF"),
        ("Saudi Arabia Division 2", "Suudi Arabistan Second Division, Group A"),
        ("Spanish Segunda División RFEF", "İspanya Segunda RFEF"),
        ("Chinese Hong Kong Premier League", "Hong Kong Premier Lig"),
        ("British Super League Basketball", "İngiltere SLB"),
    ]
    for source, expected in cases:
        assert provider._normalize_competition(source) == provider._normalize(expected)



def test_supplemental_fixture_cap_rejects_above_200_with_accurate_message():
    client = FakeIddaaClient([])
    provider = IddaaComOddsProvider(client, clock=lambda: NOW)
    try:
        provider.discover_mbs_one_fixtures(
            FakeSportScoreSearch({}),
            [],
            now=NOW,
            start_date=NOW.date(),
            end_date=NOW.date(),
            max_supplemental_fixtures=201,
        )
    except DataValidationError as exc:
        assert str(exc) == "max_supplemental_fixtures 1-200 arasında olmalıdır."
    else:
        raise AssertionError("A supplemental cap above 200 must be rejected")



def test_january_first_live_same_kickoff_team_aliases_are_competition_scoped():
    provider = IddaaComOddsProvider(FakeIddaaClient([]), clock=lambda: NOW)
    cases = [
        ("İspanya Primera RFEF", "Murcia", "Real Murcia"),
        ("İspanya Primera RFEF", "Lugo", "CD Lugo"),
        ("Hong Kong Premier Lig", "LEE Man Warriors FC", "Lee Man"),
    ]
    for competition, incoming, expected in cases:
        normalized, applied = provider._normalize_team(incoming, competition)
        assert applied is True
        assert normalized == provider._normalize(expected)
        unchanged, unrelated_applied = provider._normalize_team(
            incoming, "unrelated competition"
        )
        assert unrelated_applied is False
        assert unchanged == provider._normalize(incoming)


