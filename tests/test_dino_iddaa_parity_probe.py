from datetime import datetime, timedelta, timezone

from scripts.engine.data.iddaa_com import IddaaComClient, IddaaComOddsProvider
from scripts.engine.data.dino_markets import DinoIddaaOddsProvider
from scripts.engine.schemas import Fixture
from scripts.probe_dino_iddaa_parity import run_probe


NOW = datetime(2026, 12, 23, 20, 0, tzinfo=timezone.utc)


def _event_markets(home="1.80", draw="3.50", away="4.20"):
    return [
        {
            "t": 1,
            "st": 1,
            "o": [
                {"n": "1", "odd": home},
                {"n": "0", "odd": draw},
                {"n": "2", "odd": away},
            ],
        },
        {
            "t": 2,
            "st": 101,
            "sov": "2.5",
            "o": [
                {"n": "Üst", "odd": "1.90"},
                {"n": "Alt", "odd": "1.95"},
            ],
        },
    ]


class FakeOfficialIddaaClient:
    def __init__(self, *, detail_markets=None, detail_mbs=1):
        self.competitions = [{"i": "100", "si": "1", "n": "Premier League"}]
        self.events = [{
            "i": "event-1001",
            "ci": "100",
            "si": 1,
            "hn": "Home FC",
            "an": "Away FC",
            "d": int((NOW + timedelta(hours=2)).timestamp()),
            "mbc": 1,
        }]
        self.detail_markets = detail_markets or _event_markets()
        self.detail_mbs = detail_mbs

    def list_competitions(self):
        return self.competitions

    def get_events(self, sport_id):
        return self.events if sport_id == 1 else []

    def get_event_details(self, event_id):
        return {
            "i": event_id,
            "ci": "100",
            "hn": "Home FC",
            "an": "Away FC",
            "mbc": self.detail_mbs,
            "m": self.detail_markets,
        }


class FakeDinoClient:
    def __init__(self, *, home="1.80", draw="3.50", away="4.20", event_home="Home FC"):
        self.leagues = [{
            "league": "epl",
            "sport": "soccer",
            "name": "Premier League",
            "kind": "game",
        }]
        self.event_home = event_home
        self.event_prices = (home, draw, away)

    def list_books(self):
        return [{"key": "iddaa_tr", "name": "Iddaa"}]

    def list_leagues(self):
        return self.leagues

    def get_odds(self, league, **kwargs):
        home, draw, away = self.event_prices
        kickoff = (NOW + timedelta(hours=2)).isoformat()
        event = {
            "id": "dino-event-1",
            "kind": "game",
            "sport": "soccer",
            "league": "epl",
            "start_time": kickoff,
            "live": False,
            "status": "scheduled",
            "home": {"name": self.event_home},
            "away": {"name": "Away FC"},
            "books": [{
                "key": "iddaa_tr",
                "markets": [
                    {
                        "key": "moneyline_3way",
                        "period": "game",
                        "main": True,
                        "paused": False,
                        "updated_at": NOW.isoformat(),
                        "outcomes": [
                            {"side": "home", "price": home},
                            {"side": "draw", "price": draw},
                            {"side": "away", "price": away},
                        ],
                    },
                    {
                        "key": "total",
                        "line": "2.5",
                        "period": "game",
                        "main": True,
                        "paused": False,
                        "updated_at": NOW.isoformat(),
                        "outcomes": [
                            {"side": "over", "price": "1.90"},
                            {"side": "under", "price": "1.95"},
                        ],
                    },
                ],
            }],
        }
        return {
            "as_of": NOW.isoformat(),
            "events": [event],
            "next_cursor": None,
        }


def test_shadow_audit_reports_exact_price_parity_but_never_authorizes_prices(tmp_path):
    report = run_probe(
        FakeOfficialIddaaClient(),
        FakeDinoClient(),
        now=NOW,
        report_path=tmp_path / "reports" / "parity.json",
    )

    assert report["status"] == "SUCCEEDED"
    assert report["scope"] == "shadow_provider_diagnostic_only"
    assert report["primary_source"] == "iddaa.com:sportsbookv2"
    assert report["comparison_source"] == "dino.markets:iddaa_tr"
    assert report["shadow_prices_authorized_for_ev"] is False
    assert "does not authorize" in report["note"]
    assert report["official_mbs_one_events"] == 1
    assert report["official_details_verified"] == 1
    assert report["shadow_events_matched"] == 1
    assert report["market_pairs_compared"] == 5
    assert report["exact_price_matches"] == 5
    assert report["mismatched_price_pairs"] == 0
    assert report["events_with_full_exact_market_parity"] == 1
    assert report["parity_verified"] is False
    assert report["prices_authorized_for_ev"] is False


def test_shadow_audit_exposes_price_mismatches_without_authorizing_feed(tmp_path):
    report = run_probe(
        FakeOfficialIddaaClient(),
        FakeDinoClient(home="1.81"),
        now=NOW,
        report_path=tmp_path / "reports" / "parity.json",
    )

    assert report["market_pairs_compared"] == 5
    assert report["exact_price_matches"] == 4
    assert report["mismatched_price_pairs"] == 1
    assert report["events_with_any_price_mismatch"] == 1
    assert report["events_with_full_exact_market_parity"] == 0
    assert report["prices_authorized_for_ev"] is False


def test_shadow_audit_fails_closed_on_wrong_event_identity(tmp_path):
    report = run_probe(
        FakeOfficialIddaaClient(),
        FakeDinoClient(event_home="Different FC"),
        now=NOW,
        report_path=tmp_path / "reports" / "parity.json",
    )

    assert report["shadow_events_matched"] == 0
    assert report["shadow_events_without_match"] == 1
    assert report["market_pairs_compared"] == 0
    assert report["prices_authorized_for_ev"] is False


def test_shadow_audit_rejects_detail_mbs_mismatch(tmp_path):
    report = run_probe(
        FakeOfficialIddaaClient(detail_mbs=2),
        FakeDinoClient(),
        now=NOW,
        report_path=tmp_path / "reports" / "parity.json",
    )

    assert report["official_details_rejected"] == 1
    assert report["fixtures_sent_to_shadow_provider"] == 0
    assert report["prices_authorized_for_ev"] is False
