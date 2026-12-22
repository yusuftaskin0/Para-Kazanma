"""Offline tests for resolving SportScore summary URLs to real match IDs."""
import unittest
import threading
import time
from unittest.mock import patch

from scripts.sportscore_client import SportScoreClient, SportScoreError
from scripts.engine.data.football import FootballDataService
from scripts.engine.data.basketball import BasketballDataService


class FixtureIdentityResolutionTests(unittest.TestCase):
    def setUp(self):
        self.client = SportScoreClient(max_retries=0)
        self.calls = []

    def tearDown(self):
        self.client.close()

    def fake_details(self, sport, match_id=None, slug=None, max_retries=None, timeout=None):
        self.calls.append((sport, match_id, slug))
        candidate = match_id or slug
        if sport == "football":
            detail_id = candidate
        else:
            detail_id = "provider-basketball-id-991"
        return {
            "sport": sport,
            "match": {
                "id": detail_id,
                "home": "Alpha Club",
                "away": "Beta Club",
                "competition": "Premier Competition",
                "time": "2027-01-01T17:00:00Z",
                "status": "notstarted",
                "url": "https://sportscore.com/match/provider-detail",
            },
        }

    def test_football_uses_url_tail_as_exact_provider_id(self):
        self.client.get_match_details = self.fake_details
        row = {
            "home": "Alpha Club",
            "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-01T20:00:00+03:00",
            "url": "https://sportscore.com/football/match/football-provider-id-123",
        }
        resolved = self.client.resolve_fixture_identities("football", [row])
        self.assertEqual(resolved[0]["id"], "football-provider-id-123")
        self.assertEqual(self.calls, [("football", "football-provider-id-123", None)])

    def test_basketball_uses_url_tail_as_slug_and_reads_provider_id(self):
        self.client.get_match_details = self.fake_details
        row = {
            "home": "Alpha Club",
            "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-01T17:00:00+00:00",
            "url": "https://sportscore.com/basketball/game/alpha-vs-beta-2027",
        }
        resolved = self.client.resolve_fixture_identities("basketball", [row])
        self.assertEqual(resolved[0]["id"], "provider-basketball-id-991")
        self.assertEqual(self.calls, [("basketball", None, "alpha-vs-beta-2027")])

    def test_rejects_one_ambiguous_row_but_keeps_other_valid_fixtures(self):
        def mixed_details(sport, match_id=None, slug=None, max_retries=None, timeout=None):
            self.calls.append((sport, match_id, slug))
            if slug == "ambiguous-team-pair":
                return {"match": {
                    "id": "provider-id-other-season",
                    "home": "Different Home",
                    "away": "Different Away",
                    "competition": "Premier Competition",
                    "time": "2027-01-01T17:00:00Z",
                }}
            return {"match": {
                "id": "provider-id-valid",
                "home": "Alpha Club",
                "away": "Beta Club",
                "competition": "Premier Competition",
                "time": "2027-01-01T17:00:00Z",
            }}

        self.client.get_match_details = mixed_details
        valid = {
            "home": "Alpha Club", "away": "Beta Club",
            "competition": "Premier Competition", "time": "2027-01-01T17:00:00Z",
            "url": "https://sportscore.com/basketball/game/valid-team-pair",
        }
        ambiguous = {
            "home": "Alpha Club", "away": "Beta Club",
            "competition": "Premier Competition", "time": "2027-01-02T17:00:00Z",
            "url": "https://sportscore.com/basketball/game/ambiguous-team-pair",
        }
        resolved = self.client.resolve_fixture_identities("basketball", [valid, ambiguous])
        self.assertEqual(len(resolved), 1)
        self.assertEqual(resolved[0]["id"], "provider-id-valid")

    def test_caches_failed_lookup_to_avoid_repeated_requests(self):
        def failed_details(sport, match_id=None, slug=None, max_retries=None, timeout=None):
            self.calls.append((sport, match_id, slug))
            raise SportScoreError("temporary provider failure")

        self.client.get_match_details = failed_details
        row = {
            "home": "Alpha Club", "away": "Beta Club",
            "competition": "Premier Competition", "time": "2027-01-01T17:00:00Z",
            "url": "https://sportscore.com/basketball/game/alpha-vs-beta-2027",
        }
        with self.assertRaises(SportScoreError):
            self.client.resolve_fixture_identities("basketball", [row, dict(row), dict(row)])
        self.assertEqual(len(self.calls), 1)

    def test_caches_detail_lookup_for_repeated_slug(self):
        self.client.get_match_details = self.fake_details
        row = {
            "home": "Alpha Club", "away": "Beta Club",
            "competition": "Premier Competition", "time": "2027-01-01T17:00:00Z",
            "url": "https://sportscore.com/basketball/game/alpha-vs-beta-2027",
        }
        resolved = self.client.resolve_fixture_identities("basketball", [row, dict(row)])
        self.assertEqual(len(resolved), 1)
        self.assertEqual(len(self.calls), 1)

    def test_rejects_slug_result_for_a_different_kickoff(self):
        self.client.get_match_details = self.fake_details
        row = {
            "home": "Alpha Club",
            "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-02T17:00:00Z",
            "url": "https://sportscore.com/basketball/game/alpha-vs-beta-2027",
        }
        with self.assertRaises(SportScoreError):
            self.client.resolve_fixture_identities("basketball", [row])

    def test_rejects_detail_without_provider_identity(self):
        def no_identity(sport, match_id=None, slug=None, max_retries=None, timeout=None):
            return {
                "match": {
                    "home": "Alpha Club",
                    "away": "Beta Club",
                    "competition": "Premier Competition",
                    "time": "2027-01-01T17:00:00Z",
                }
            }

        self.client.get_match_details = no_identity
        row = {
            "home": "Alpha Club",
            "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-01T17:00:00Z",
            "url": "https://sportscore.com/basketball/game/alpha-vs-beta-2027",
        }
        with self.assertRaises(SportScoreError):
            self.client.resolve_fixture_identities("basketball", [row])

    def test_rejects_non_sportscore_urls(self):
        row = {
            "home": "Alpha Club",
            "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-01T17:00:00Z",
            "url": "https://not-sportscore.example/basketball/game/alpha-vs-beta-2027",
        }
        with self.assertRaises(SportScoreError):
            self.client.resolve_fixture_identities("basketball", [row])

    def test_preserves_existing_provider_id_without_network_lookup(self):
        row = {
            "id": "already-issued-1",
            "home": "Alpha Club",
            "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-01T17:00:00Z",
        }
        resolved = self.client.resolve_fixture_identities("football", [row, row])
        self.assertEqual(len(resolved), 1)
        self.assertEqual(resolved[0]["id"], "already-issued-1")
        self.assertEqual(self.calls, [])


    def test_caps_and_rotates_unique_fixture_detail_lookups(self):
        rows = []
        details = {}
        for index in range(25):
            slug = f"alpha-beta-event-{index:02d}"
            home = f"Alpha Club {index}"
            away = f"Beta Club {index}"
            kickoff = f"2027-01-{(index % 27) + 1:02d}T17:00:00Z"
            rows.append({
                "home": home, "away": away,
                "competition": "Premier Competition", "time": kickoff,
                "url": f"https://sportscore.com/basketball/game/{slug}",
            })
            details[slug] = {
                "id": f"provider-basketball-id-{index}",
                "home": home, "away": away,
                "competition": "Premier Competition", "time": kickoff,
            }

        def limited_details(sport, match_id=None, slug=None, max_retries=None, timeout=None):
            self.calls.append((sport, match_id, slug))
            return {"match": details[slug]}

        self.client.get_match_details = limited_details
        resolved = self.client.resolve_fixture_identities(
            "basketball", rows, max_detail_lookups=5
        )
        self.assertEqual(len(self.calls), 5)
        self.assertEqual(len(resolved), 5)
        self.assertEqual(len({row["id"] for row in resolved}), 5)

    def test_fixture_detail_lookup_budget_must_be_nonnegative_integer(self):
        row = {
            "home": "Alpha Club", "away": "Beta Club",
            "competition": "Premier Competition", "time": "2027-01-01T17:00:00Z",
            "url": "https://sportscore.com/basketball/game/alpha-vs-beta-2027",
        }
        for invalid in (-1, 1.5, True, "5"):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    self.client.resolve_fixture_identities(
                        "basketball", [row], max_detail_lookups=invalid
                    )

    def test_football_service_runs_production_resolver_before_normalizing(self):
        row = {
            "home": "Alpha Club",
            "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-01T17:00:00Z",
            "url": "https://sportscore.com/football/match/football-provider-id-123",
            "s": "provider-status-code",
        }
        self.client.get_fixtures_range = lambda **kwargs: [row]

        def details(sport, match_id=None, slug=None, max_retries=None, timeout=None):
            self.assertEqual(sport, "football")
            self.assertEqual(match_id, "football-provider-id-123")
            self.assertIsNone(slug)
            return {"match": {
                "id": "football-provider-id-123",
                "home": "Alpha Club",
                "away": "Beta Club",
                "competition": "Premier Competition",
                "time": "2027-01-01T17:00:00Z",
            }}

        self.client.get_match_details = details
        fixtures = FootballDataService(self.client).upcoming(
            "2027-01-01", "2027-01-01"
        )
        self.assertEqual(len(fixtures), 1)
        self.assertEqual(fixtures[0].provider_match_id, "football-provider-id-123")
        self.assertEqual(fixtures[0].source_payload["s"], "provider-status-code")

    def test_basketball_service_resolves_slug_to_provider_issued_id(self):
        row = {
            "home": "Alpha Club",
            "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-01T17:00:00Z",
            "url": "https://sportscore.com/basketball/game/alpha-vs-beta-2027",
            "s": "provider-status-code",
        }
        self.client.get_fixtures_range = lambda **kwargs: [row]

        def details(sport, match_id=None, slug=None, max_retries=None, timeout=None):
            self.assertEqual(sport, "basketball")
            self.assertIsNone(match_id)
            self.assertEqual(slug, "alpha-vs-beta-2027")
            return {"match": {
                "id": "basketball-provider-id-991",
                "home": "Alpha Club",
                "away": "Beta Club",
                "competition": "Premier Competition",
                "time": "2027-01-01T17:00:00Z",
            }}

        self.client.get_match_details = details
        fixtures = BasketballDataService(self.client).upcoming(
            "2027-01-01", "2027-01-01"
        )
        self.assertEqual(len(fixtures), 1)
        self.assertEqual(fixtures[0].provider_match_id, "basketball-provider-id-991")
        self.assertEqual(fixtures[0].source_payload["s"], "provider-status-code")


    def test_reuses_saved_provider_id_for_exact_timezone_normalized_event(self):
        row = {
            "home": "Alpha Club", "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-01T17:00:00Z",
            "url": "https://sportscore.com/football/match/football-provider-id-new",
        }
        saved = [{
            "provider": "SportScore", "sport": "football",
            "provider_match_id": "football-provider-id-saved",
            "fixture_identity": "sportscore:football:football-provider-id-saved",
            "home_name": " alpha   club ", "away_name": "Beta Club",
            "competition": "Premier Competition",
            "kickoff": "2027-01-01T20:00:00+03:00",
        }]
        cached, ambiguous = self.client.set_known_fixture_identities(saved)
        self.assertEqual((cached, ambiguous), (1, 0))

        def unexpected_detail(*args, **kwargs):
            raise AssertionError("Exact saved provider ID should avoid a detail lookup.")

        self.client.get_match_details = unexpected_detail
        resolved = self.client.resolve_fixture_identities("football", [row])
        self.assertEqual(len(resolved), 1)
        self.assertEqual(resolved[0]["id"], "football-provider-id-saved")

    def test_saved_identity_is_not_reused_when_kickoff_differs(self):
        row = {
            "home": "Alpha Club", "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-02T17:00:00Z",
            "url": "https://sportscore.com/football/match/football-provider-id-new",
        }
        saved = [{
            "provider": "SportScore", "sport": "football",
            "provider_match_id": "football-provider-id-saved",
            "fixture_identity": "sportscore:football:football-provider-id-saved",
            "home_name": "Alpha Club", "away_name": "Beta Club",
            "competition": "Premier Competition",
            "kickoff": "2027-01-01T17:00:00Z",
        }]
        self.client.set_known_fixture_identities(saved)

        def exact_detail(sport, match_id=None, slug=None, max_retries=None, timeout=None):
            self.calls.append((sport, match_id, slug))
            return {"match": {
                "id": "football-provider-id-new",
                "home": "Alpha Club", "away": "Beta Club",
                "competition": "Premier Competition",
                "time": "2027-01-02T17:00:00Z",
            }}

        self.client.get_match_details = exact_detail
        resolved = self.client.resolve_fixture_identities("football", [row])
        self.assertEqual(resolved[0]["id"], "football-provider-id-new")
        self.assertEqual(self.calls, [("football", "football-provider-id-new", None)])

    def test_conflicting_saved_ids_are_quarantined_and_live_detail_is_used(self):
        base = {
            "provider": "SportScore", "sport": "football",
            "home_name": "Alpha Club", "away_name": "Beta Club",
            "competition": "Premier Competition",
            "kickoff": "2027-01-01T17:00:00Z",
        }
        saved = [
            {**base, "provider_match_id": "football-provider-id-one",
             "fixture_identity": "sportscore:football:football-provider-id-one"},
            {**base, "provider_match_id": "football-provider-id-two",
             "fixture_identity": "sportscore:football:football-provider-id-two"},
        ]
        cached, ambiguous = self.client.set_known_fixture_identities(saved)
        self.assertEqual((cached, ambiguous), (0, 1))
        row = {
            "home": "Alpha Club", "away": "Beta Club",
            "competition": "Premier Competition",
            "time": "2027-01-01T17:00:00Z",
            "url": "https://sportscore.com/football/match/football-provider-id-live",
        }

        def exact_detail(sport, match_id=None, slug=None, max_retries=None, timeout=None):
            self.calls.append((sport, match_id, slug))
            return {"match": {
                "id": "football-provider-id-live",
                "home": "Alpha Club", "away": "Beta Club",
                "competition": "Premier Competition",
                "time": "2027-01-01T17:00:00Z",
            }}

        self.client.get_match_details = exact_detail
        resolved = self.client.resolve_fixture_identities("football", [row])
        self.assertEqual(resolved[0]["id"], "football-provider-id-live")
        self.assertEqual(len(self.calls), 1)



class RequestSchedulerConcurrencyTests(unittest.TestCase):
    def test_waiting_call_does_not_hold_scheduler_lock(self):
        client = SportScoreClient(min_request_interval=0.01)
        client._next_request_at = time.monotonic() + 0.5

        first_sleep = threading.Event()
        second_sleep = threading.Event()
        release_first = threading.Event()
        counter_lock = threading.Lock()
        sleep_count = 0
        real_sleep = time.sleep

        def controlled_sleep(delay):
            nonlocal sleep_count
            with counter_lock:
                sleep_count += 1
                current = sleep_count
            if current == 1:
                first_sleep.set()
                release_first.wait(timeout=1)
            elif current == 2:
                second_sleep.set()
            real_sleep(delay)

        first = threading.Thread(target=client._wait_for_request_slot)
        second = threading.Thread(target=client._wait_for_request_slot)
        try:
            with patch("scripts.sportscore_client.time.sleep", side_effect=controlled_sleep):
                first.start()
                self.assertTrue(first_sleep.wait(timeout=1))
                second.start()
                second_entered_wait = second_sleep.wait(timeout=1.0)
                release_first.set()
                first.join(timeout=2)
                second.join(timeout=2)

            self.assertTrue(
                second_entered_wait,
                "A waiting request must not block other callers from the scheduler lock.",
            )
            self.assertFalse(first.is_alive())
            self.assertFalse(second.is_alive())
        finally:
            release_first.set()
            client.close()


if __name__ == "__main__":
    unittest.main()
