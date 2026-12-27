"""Strict provider-identity matching for manually supplied iddaa.com odds."""
from datetime import datetime, timedelta, timezone
import json
import tempfile
import unittest
from pathlib import Path

from scripts.engine.errors import DataValidationError
from scripts.engine.data.odds import IddaaOddsSnapshot, IddaaOddsStore
from scripts.engine.schemas import Fixture


class IddaaOddsStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "iddaa_odds.json"
        self.now = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
        self.fixture = Fixture(
            "football", "Home", "Away", "League",
            self.now + timedelta(hours=2), "SportScore", "fixture-123",
        )

    def tearDown(self):
        self.temp.cleanup()

    def payload(self):
        return {
            "schema_version": 1,
            "bookmaker": "iddaa.com",
            "captured_at": (self.now - timedelta(minutes=15)).isoformat(),
            "fixtures": [{
                "sport": "football",
                "provider": "SportScore",
                "provider_match_id": "fixture-123",
                "mbs": 1,
                "markets": {"home_win": 1.85, "draw": 3.2, "away_win": 4.1},
            }],
        }

    def write(self, payload):
        self.path.write_text(json.dumps(payload), encoding="utf-8")

    def test_manual_snapshot_requires_explicit_supported_mbs(self):
        payload = self.payload()
        payload["fixtures"][0].pop("mbs")
        self.write(payload)
        with self.assertRaises(DataValidationError):
            IddaaOddsStore(self.path).load_optional(now=self.now)

    def test_manual_snapshot_rejects_unsupported_or_malformed_mbs(self):
        for value in (0, 3, "1", True, 1.0):
            payload = self.payload()
            payload["fixtures"][0]["mbs"] = value
            self.write(payload)
            with self.subTest(mbs=value):
                with self.assertRaises(DataValidationError):
                    IddaaOddsStore(self.path).load_optional(now=self.now)

    def test_rejects_non_iddaa_bookmaker(self):
        payload = self.payload()
        payload["bookmaker"] = "Misli"
        self.write(payload)
        with self.assertRaises(DataValidationError):
            IddaaOddsStore(self.path).load_optional(now=self.now)

    def test_loads_fresh_snapshot_and_joins_exact_provider_identity(self):
        self.write(self.payload())
        snapshot = IddaaOddsStore(self.path).load_optional(now=self.now)
        self.assertIsNotNone(snapshot)
        self.assertEqual(snapshot.lookup(self.fixture)["home_win"], 1.85)
        self.assertTrue(snapshot.mbs_one_verified)

    def test_snapshot_freshness_accepts_exact_15_minute_boundary(self):
        self.write(self.payload())
        snapshot = IddaaOddsStore(self.path).load_optional(now=self.now)
        self.assertTrue(snapshot.is_fresh(now=self.now))

    def test_snapshot_freshness_rejects_older_or_future_capture(self):
        self.write(self.payload())
        snapshot = IddaaOddsStore(self.path).load_optional(now=self.now)
        self.assertFalse(snapshot.is_fresh(now=self.now + timedelta(minutes=1)))
        self.assertFalse(snapshot.is_fresh(now=self.now - timedelta(minutes=16)))

    def test_direct_sportsbook_requires_verified_source_update_timestamp(self):
        key = ("football", "sportscore", "fixture-123")
        snapshot = IddaaOddsSnapshot(
            bookmaker="iddaa.com",
            captured_at=self.now,
            fixtures={key: {"home_win": 1.85}},
            source="iddaa.com:sportsbookv2",
        )
        self.assertFalse(snapshot.is_fresh(now=self.now))

    def test_direct_sportsbook_uses_oldest_verified_source_update_timestamp(self):
        key = ("football", "sportscore", "fixture-123")
        snapshot = IddaaOddsSnapshot(
            bookmaker="iddaa.com",
            captured_at=self.now,
            fixtures={key: {"home_win": 1.85}},
            source="iddaa.com:sportsbookv2",
            source_updated_at=self.now - timedelta(minutes=15),
            source_timestamp_verified=True,
            source_timestamp_source="HTTP Last-Modified",
        )
        self.assertTrue(snapshot.is_fresh(now=self.now))
        self.assertFalse(snapshot.is_fresh(now=self.now + timedelta(seconds=1)))
        self.assertFalse(
            IddaaOddsSnapshot(
                bookmaker="iddaa.com",
                captured_at=self.now,
                fixtures={key: {"home_win": 1.85}},
                source="iddaa.com:sportsbookv2",
                source_updated_at=self.now - timedelta(minutes=16),
                source_timestamp_verified=True,
                source_timestamp_source="HTTP Last-Modified",
            ).is_fresh(now=self.now)
        )

    def test_provider_match_id_is_not_fuzzy_matched(self):
        self.write(self.payload())
        snapshot = IddaaOddsStore(self.path).load_optional(now=self.now)
        wrong = Fixture(
            "football", "Home", "Away", "League",
            self.fixture.kickoff, "SportScore", "different-id",
        )
        self.assertIsNone(snapshot.lookup(wrong))

    def test_missing_snapshot_is_optional(self):
        self.assertIsNone(IddaaOddsStore(self.path).load_optional(now=self.now))

    def test_stale_snapshot_is_rejected(self):
        payload = self.payload()
        payload["captured_at"] = (self.now - timedelta(hours=25)).isoformat()
        self.write(payload)
        with self.assertRaises(DataValidationError):
            IddaaOddsStore(self.path).load_optional(now=self.now)

    def test_snapshot_older_than_15_minutes_is_rejected(self):
        payload = self.payload()
        payload["captured_at"] = (self.now - timedelta(minutes=16)).isoformat()
        self.write(payload)
        with self.assertRaises(DataValidationError):
            IddaaOddsStore(self.path).load_optional(now=self.now)

    def test_future_snapshot_is_rejected(self):
        payload = self.payload()
        payload["captured_at"] = (self.now + timedelta(minutes=10)).isoformat()
        self.write(payload)
        with self.assertRaises(DataValidationError):
            IddaaOddsStore(self.path).load_optional(now=self.now)

    def test_duplicate_fixture_identity_is_rejected(self):
        payload = self.payload()
        payload["fixtures"].append(dict(payload["fixtures"][0]))
        self.write(payload)
        with self.assertRaises(DataValidationError):
            IddaaOddsStore(self.path).load_optional(now=self.now)

    def test_bool_schema_version_is_rejected(self):
        payload = self.payload()
        payload["schema_version"] = True
        self.write(payload)
        with self.assertRaises(DataValidationError):
            IddaaOddsStore(self.path).load_optional(now=self.now)

    def test_invalid_now_type_is_rejected(self):
        self.write(self.payload())
        with self.assertRaises(DataValidationError):
            IddaaOddsStore(self.path).load_optional(now="not-a-datetime")

    def test_empty_fixture_snapshot_is_valid_but_has_no_match(self):
        payload = self.payload()
        payload["fixtures"] = []
        self.write(payload)
        snapshot = IddaaOddsStore(self.path).load_optional(now=self.now)
        self.assertEqual(dict(snapshot.fixtures), {})

    def test_invalid_decimal_odds_are_rejected(self):
        payload = self.payload()
        payload["fixtures"][0]["markets"]["home_win"] = 1.0
        self.write(payload)
        with self.assertRaises(DataValidationError):
            IddaaOddsStore(self.path).load_optional(now=self.now)

    def test_manual_snapshot_accepts_mbs_two_and_preserves_it_by_fixture(self):
        payload = self.payload()
        payload["fixtures"][0]["mbs"] = 2
        self.write(payload)
        snapshot = IddaaOddsStore(self.path).load_optional(now=self.now)
        self.assertEqual(snapshot.lookup(self.fixture)["home_win"], 1.85)
        self.assertEqual(snapshot.mbs_for(self.fixture), 2)
        self.assertFalse(snapshot.mbs_one_verified)


if __name__ == "__main__":
    unittest.main()
