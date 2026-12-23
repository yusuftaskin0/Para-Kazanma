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
        self.assertEqual(
            row["calibration_source_probabilities"], row["probabilities"]
        )
        self.assertEqual(len(self.store.list_records()), 1)
        self.assertEqual(json.loads(self.path.read_text())["odds"]["home_win"], 1.8)

    def test_provider_slugs_are_persisted_from_all_supported_nested_team_shapes(self):
        payloads = (
            {
                "homeTeam": {"teamSlug": "Home-FC"},
                "awayTeam": {"url_slug": "Away-FC"},
                "competition": {"slug": "Premier-League"},
                "url": "/football/matches/home-vs-away",
            },
            {
                "teams": {
                    "home": {"slug": "Home-FC"},
                    "away": {"team_slug": "Away-FC"},
                },
                "league": {"slug": "Premier-League"},
            },
            {
                "home_team": {"slug": "Home-FC"},
                "away_team": {"slug": "Away-FC"},
                "competition_slug": "Premier-League",
            },
        )
        for index, payload in enumerate(payloads):
            with self.subTest(payload=payload):
                isolated_store = PredictionStore(
                    self.path.parent / f"predictions-{index}.jsonl"
                )
                fixture = Fixture(
                    "football", "Home", "Away", "League",
                    self.now + timedelta(days=1), "SportScore",
                    f"match-{index}", payload,
                )
                prediction = ModelPrediction(
                    "football", fixture.identity, "football-v1", 95, 1.5, 0.9,
                    {"home_win": 0.5, "draw": 0.28, "away_win": 0.22},
                )
                simulation = SimulationBundle(
                    "football", fixture.identity,
                    self.simulation.monte_carlo, self.simulation.stress_test,
                    self.simulation.bootstrap, 7,
                )
                row = isolated_store.save(
                    fixture, self.quality, prediction, simulation,
                    recorded_at=self.now,
                )
                self.assertEqual(row["provider_event"]["home_slug"], "home-fc")
                self.assertEqual(row["provider_event"]["away_slug"], "away-fc")
                self.assertEqual(row["provider_event"]["competition_slug"], "premier-league")

    def test_provider_slugs_are_persisted_from_all_supported_nested_team_shapes(self):
        payloads = (
            {
                "homeTeam": {"teamSlug": "Home-FC"},
                "awayTeam": {"url_slug": "Away-FC"},
                "competition": {"slug": "Premier-League"},
                "url": "/football/matches/home-vs-away",
            },
            {
                "teams": {
                    "home": {"slug": "Home-FC"},
                    "away": {"team_slug": "Away-FC"},
                },
                "league": {"slug": "Premier-League"},
            },
            {
                "home_team": {"slug": "Home-FC"},
                "away_team": {"slug": "Away-FC"},
                "competition_slug": "Premier-League",
            },
        )
        for index, payload in enumerate(payloads):
            with self.subTest(payload=payload):
                fixture = Fixture(
                    "football", "Home", "Away", "League",
                    self.now + timedelta(days=1), "SportScore",
                    f"match-{index}", payload,
                )
                prediction = ModelPrediction(
                    "football", fixture.identity, "football-v1", 95, 1.5, 0.9,
                    {"home_win": 0.5, "draw": 0.28, "away_win": 0.22},
                )
                simulation = SimulationBundle(
                    "football", fixture.identity,
                    self.simulation.monte_carlo, self.simulation.stress_test,
                    self.simulation.bootstrap, 7,
                )
                row = self.store.save(
                    fixture, self.quality, prediction, simulation,
                    recorded_at=self.now,
                )
                self.assertEqual(row["provider_event"]["home_slug"], "home-fc")
                self.assertEqual(row["provider_event"]["away_slug"], "away-fc")
                self.assertEqual(row["provider_event"]["competition_slug"], "premier-league")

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

    def test_cross_provider_event_key_uses_explicit_league_alias(self):
        sportscore_fixture = Fixture(
            "football", "Home", "Away", "EuroLeague",
            self.fixture.kickoff, "SportScore", "sportscore-1", {},
        )
        prediction = ModelPrediction(
            "football", sportscore_fixture.identity, "football-v1", 95,
            1.5, 0.9,
            {"home_win": 0.5, "draw": 0.28, "away_win": 0.22},
        )
        simulation = SimulationBundle(
            "football", sportscore_fixture.identity,
            self.simulation.monte_carlo, self.simulation.stress_test,
            self.simulation.bootstrap, 7,
        )
        self.store.save(
            sportscore_fixture, self.quality, prediction, simulation,
            recorded_at=self.now,
        )
        aliases = {"EuroLeague": "Euroleague"}
        _, existing = self.store.existing_prediction_keys(competition_aliases=aliases)
        iddaa_fixture = Fixture(
            "football", "Home", "Away", "Euroleague",
            self.fixture.kickoff, "iddaa.com", "iddaa-1", {},
        )
        candidate = self.store.event_key_for_fixture(
            iddaa_fixture, "default", "football-v1",
            competition_aliases=aliases,
        )
        self.assertIn(candidate, existing)

    def test_quality_80_is_accepted_for_prediction_persistence(self):
        quality = DataQuality(80, True)
        prediction = ModelPrediction(
            "football", self.fixture.identity, "football-v1", 80, 1.5, 0.9,
            {"home_win": 0.5, "draw": 0.28, "away_win": 0.22},
        )
        row = self.store.save(
            self.fixture, quality, prediction, self.simulation, recorded_at=self.now
        )
        self.assertEqual(row["data_quality"]["score"], 80)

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


    def _save_with_probabilities(self, probabilities, odds, **kwargs):
        prediction = ModelPrediction(
            "football", self.fixture.identity, "football-v1", 95,
            1.5, 0.9, probabilities,
        )
        return self.store.save(
            self.fixture, self.quality, prediction, self.simulation,
            odds=odds, recorded_at=self.now, **kwargs,
        )

    def test_missing_iddaa_odds_never_creates_value_candidate(self):
        row = self.save()
        self.assertEqual(row["bet_assessment"]["status"], "ODDS_REQUIRED")
        self.assertEqual(row["bet_assessment"]["probability_gate"], "BELOW_THRESHOLD")
        self.assertEqual(row["bet_assessment"]["best_model_probability"], 0.5)
        self.assertEqual(row["bet_assessment"]["best_model_market"], "home_win")
        self.assertIsNone(row["bet_assessment"]["expected_value_per_unit"])

    def test_70_percent_gate_and_positive_ev_create_review_candidate(self):
        row = self._save_with_probabilities(
            {"home_win": 0.75, "draw": 0.15, "away_win": 0.10},
            {"home_win": 1.50},
            minimum_pick_probability=0.70,
            odds_captured_at=self.now,
        )
        assessment = row["bet_assessment"]
        self.assertEqual(assessment["status"], "VALUE_CANDIDATE_REVIEW")
        self.assertEqual(assessment["market"], "home_win")
        self.assertAlmostEqual(assessment["expected_value_per_unit"], 0.125)
        self.assertEqual(row["odds_captured_at"], self.now.isoformat())

    def test_unverified_dino_prices_are_saved_but_never_create_ev_candidate(self):
        row = self._save_with_probabilities(
            {"home_win": 0.75, "draw": 0.15, "away_win": 0.10},
            {"home_win": 2.10},
            odds_captured_at=self.now,
            odds_source="dino.markets:iddaa_tr",
            odds_parity_verified=False,
        )
        self.assertEqual(row["odds"]["home_win"], 2.10)
        self.assertEqual(row["odds_source"], "dino.markets:iddaa_tr")
        self.assertFalse(row["odds_parity_verified"])
        self.assertEqual(
            row["bet_assessment"]["status"], "ODDS_SOURCE_PARITY_UNVERIFIED"
        )
        self.assertIsNone(row["bet_assessment"]["expected_value_per_unit"])
        self.assertIsNone(row["bet_assessment"]["edge"])

    def test_high_probability_without_positive_ev_is_not_candidate(self):
        row = self._save_with_probabilities(
            {"home_win": 0.75, "draw": 0.15, "away_win": 0.10},
            {"home_win": 1.20},
            minimum_pick_probability=0.70,
        )
        self.assertEqual(
            row["bet_assessment"]["status"], "NO_POSITIVE_EXPECTED_VALUE"
        )
        self.assertLessEqual(row["bet_assessment"]["expected_value_per_unit"], 0)

    def test_probability_below_70_percent_is_filtered_even_with_odds(self):
        row = self.save(odds={"home_win": 2.0})
        self.assertEqual(
            row["bet_assessment"]["status"], "BELOW_MINIMUM_CONFIDENCE"
        )

    def test_pick_threshold_cannot_be_lowered_below_70_percent(self):
        with self.assertRaises(DataValidationError):
            self.save(minimum_pick_probability=0.69)


if __name__ == "__main__":
    unittest.main()
