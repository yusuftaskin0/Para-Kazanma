"""Tests for immutable pre-match prediction persistence."""
from datetime import datetime, timedelta, timezone
import json
import tempfile
import unittest
from pathlib import Path

from scripts.engine.errors import DataValidationError, PersistenceError
from scripts.engine.models.common import ModelPrediction
from scripts.engine.schemas import DataQuality, Fixture
from scripts.engine.simulation.common import SimulationBundle, SimulationResult
from scripts.engine.storage.predictions import PredictionStore


class PredictionStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "predictions.jsonl"
        self.store = PredictionStore(self.path)
        self.now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.fixture = Fixture(
            "football", "Home", "Away", "League", self.now + timedelta(days=1),
            "SportScore", "match-123",
            {"home_slug": "home-fc", "away_slug": "away-fc",
             "competition_slug": "league", "url": "/football/matches/home-fc-vs-away-fc"},
        )
        self.quality = DataQuality(95, True)
        self.prediction = ModelPrediction("football", self.fixture.identity, "football-v1", 95, 1.5, 0.9,
            {"home_win": 0.5, "draw": 0.28, "away_win": 0.22})
        mc = SimulationResult("mc", 100, {"home_win": 0.5}, {}, 11)
        stress = SimulationResult("stress", 50, {"home_win": 0.48}, {}, 12)
        boot = SimulationResult("bootstrap", 20, {"home_win": 0.51}, {"home_win": (0.4, 0.6)}, 13)
        self.simulation = SimulationBundle("football", self.fixture.identity, mc, stress, boot, 7)

    def tearDown(self):
        self.temp.cleanup()

    def save(self, **kwargs):
        return self.store.save(self.fixture, self.quality, self.prediction, self.simulation,
                               recorded_at=self.now, **kwargs)

    def test_saves_complete_pending_record(self):
        row = self.save(odds={"home_win": 1.8})
        self.assertEqual(row["status"], "PENDING")
        self.assertEqual(row["fixture_identity"], self.fixture.identity)
        self.assertEqual(row["provider_event"], {
            "home_slug": "home-fc", "away_slug": "away-fc",
            "competition_slug": "league", "lookup_slug": "home-fc-vs-away-fc",
        })
        self.assertEqual(row["simulations"]["monte_carlo"]["runs"], 100)
        self.assertEqual(len(self.store.list_records()), 1)
        self.assertEqual(json.loads(self.path.read_text())["odds"]["home_win"], 1.8)

    def test_external_provider_url_is_not_used_as_detail_lookup_slug(self):
        fixture = Fixture(
            "football", "Home", "Away", "League", self.now + timedelta(days=1),
            "SportScore", "match-123",
            {"home_slug": "home-fc", "away_slug": "away-fc",
             "competition_slug": "league",
             "url": "https://untrusted.example/matches/external-slug"},
        )
        row = self.store.save(
            fixture, self.quality, self.prediction, self.simulation,
            recorded_at=self.now,
        )
        self.assertIsNone(row["provider_event"]["lookup_slug"])
        self.assertEqual(row["provider_event"]["home_slug"], "home-fc")

    def test_duplicate_is_rejected_without_overwrite(self):
        self.save()
        original = self.path.read_text()
        with self.assertRaises(PersistenceError):
            self.save()
        self.assertEqual(self.path.read_text(), original)

    def test_started_fixture_is_rejected(self):
        started = Fixture("football", "Home", "Away", "League", self.now, "SportScore", "match-123")
        with self.assertRaises(DataValidationError):
            self.store.save(started, self.quality, self.prediction, self.simulation, recorded_at=self.now)

    def test_different_provider_id_for_same_event_is_rejected(self):
        self.save()
        alternate_fixture = Fixture(
            "football", "Home", "Away", "League",
            self.fixture.kickoff, "SportScore", "another-provider-id",
            self.fixture.source_payload,
        )
        alternate_prediction = ModelPrediction(
            "football", alternate_fixture.identity, "football-v1", 95,
            1.5, 0.9,
            {"home_win": 0.5, "draw": 0.28, "away_win": 0.22},
        )
        alternate_simulation = SimulationBundle(
            "football", alternate_fixture.identity,
            self.simulation.monte_carlo, self.simulation.stress_test,
            self.simulation.bootstrap, 7,
        )
        with self.assertRaisesRegex(PersistenceError, "farklı sağlayıcı kimliği"):
            self.store.save(
                alternate_fixture, self.quality, alternate_prediction,
                alternate_simulation, recorded_at=self.now,
            )
        self.assertEqual(len(self.store.list_records()), 1)

    def test_existing_prediction_key_snapshot_contains_exact_event(self):
        self.save()
        identity_keys, event_keys = self.store.existing_prediction_keys()
        self.assertIn(
            (self.fixture.identity, "default", "football-v1"), identity_keys
        )
        self.assertIn(
            self.store.event_key_for_fixture(
                self.fixture, "default", "football-v1"
            ),
            event_keys,
        )

    def test_quality_75_is_accepted_for_prediction_persistence(self):
        quality = DataQuality(75, True)
        prediction = ModelPrediction(
            "football", self.fixture.identity, "football-v1", 75, 1.5, 0.9,
            {"home_win": 0.5, "draw": 0.28, "away_win": 0.22},
        )
        row = self.store.save(
            self.fixture, quality, prediction, self.simulation, recorded_at=self.now
        )
        self.assertEqual(row["data_quality"]["score"], 75)

    def test_low_quality_is_rejected(self):
        with self.assertRaises(DataValidationError):
            self.store.save(self.fixture, DataQuality(79, False), self.prediction, self.simulation, recorded_at=self.now)

    def test_mismatched_simulation_is_rejected(self):
        wrong = SimulationBundle("football", "other-id", self.simulation.monte_carlo,
                                 self.simulation.stress_test, self.simulation.bootstrap, 7)
        with self.assertRaises(DataValidationError):
            self.store.save(self.fixture, self.quality, self.prediction, wrong, recorded_at=self.now)

    def test_corrupt_jsonl_is_not_silently_ignored(self):
        self.path.write_text("{broken json\n", encoding="utf-8")
        with self.assertRaises(PersistenceError):
            self.store.list_records()

    def test_invalid_odds_rejected(self):
        with self.assertRaises(DataValidationError):
            self.save(odds={"home_win": 1.0})


if __name__ == "__main__":
    unittest.main()
