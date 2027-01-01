"""Tests for result verification and append-only settlement storage."""
from datetime import date, datetime, timedelta, timezone
import json
import tempfile
import unittest
from pathlib import Path

from scripts.engine.data.football import FootballDataService, FootballResult
from scripts.engine.data.basketball import BasketballResult
from scripts.engine.errors import DataValidationError, PersistenceError
from scripts.engine.models.common import ModelPrediction
from scripts.engine.schemas import DataQuality, Fixture
from scripts.engine.simulation.common import SimulationBundle, SimulationResult
from scripts.engine.storage.predictions import PredictionStore
from scripts.engine.storage.settlements import (
    SettlementStore,
    _bounded_detail_candidates,
    _bounded_detail_candidates_by_lookup_budget,
    _detail_lookup_request_cost,
    _bounded_date_candidates,
    _index_team_history_predictions,
    _prediction_event_key,
    _team_history_result,
)


class TeamHistoryIdentityIndexTests(unittest.TestCase):
    def test_index_keeps_exact_duplicates_together_and_excludes_other_events(self):
        first = {
            "prediction_id": "p-1",
            "sport": "football",
            "provider": "SportScore",
            "provider_match_id": "provider-1",
            "fixture_identity": "football:SportScore:provider-1",
            "home_name": "Home FC",
            "away_name": "Away FC",
            "competition": "Test League",
            "kickoff": "2026-12-26T18:00:00+00:00",
        }
        duplicate = {
            **first,
            "prediction_id": "p-2",
            "provider_match_id": "provider-2",
            "fixture_identity": "football:SportScore:provider-2",
        }
        different_kickoff = {
            **first,
            "prediction_id": "p-3",
            "kickoff": "2026-12-26T19:00:00+00:00",
        }
        different_sport = {
            **first,
            "prediction_id": "p-4",
            "sport": "basketball",
        }

        index = _index_team_history_predictions(
            [first, duplicate, different_kickoff, different_sport],
            "football",
        )
        exact_key = _prediction_event_key(first)

        self.assertEqual(
            [row["prediction_id"] for row in index[exact_key]],
            ["p-1", "p-2"],
        )
        self.assertEqual(len(index), 2)
        # Keeping both exact duplicates is intentional: the result resolver
        # must see the ambiguity and refuse to assign an ID-less score.
        self.assertEqual(
            len(_index_team_history_predictions([first, duplicate], "football")[exact_key]),
            2,
        )


class BoundedDetailCandidateTests(unittest.TestCase):
    def test_rotating_detail_windows_do_not_repeat_or_starve_backlog(self):
        rows = [{"prediction_id": f"p-{index}"} for index in range(101)]
        first = _bounded_detail_candidates(rows, 20, rotation=0)
        second = _bounded_detail_candidates(rows, 20, rotation=20)
        third = _bounded_detail_candidates(rows, 20, rotation=40)
        fourth = _bounded_detail_candidates(rows, 20, rotation=60)
        ids = lambda batch: [row["prediction_id"] for row in batch]
        self.assertEqual(ids(first), [f"p-{index}" for index in range(20)])
        self.assertEqual(ids(second), [f"p-{index}" for index in range(20, 40)])
        self.assertEqual(ids(third), [f"p-{index}" for index in range(40, 60)])
        self.assertEqual(ids(fourth), [f"p-{index}" for index in range(60, 80)])
        self.assertFalse(set(ids(first)) & set(ids(second)))
        self.assertEqual(len(set(ids(first + second + third + fourth))), 80)

    def test_rotating_detail_window_wraps_without_duplicates(self):
        rows = [{"prediction_id": f"p-{index}"} for index in range(7)]
        selected = _bounded_detail_candidates(rows, 5, rotation=5)
        self.assertEqual(
            [row["prediction_id"] for row in selected],
            ["p-5", "p-6", "p-0", "p-1", "p-2"],
        )

    def test_lookup_budget_uses_full_capacity_for_id_only_legacy_rows(self):
        rows = [{"prediction_id": f"id-{index}", "provider_match_id": f"match-{index}"} for index in range(100)]
        selected, used, deferred = _bounded_detail_candidates_by_lookup_budget(
            rows, 60, rotation=0
        )
        self.assertEqual(len(selected), 60)
        self.assertEqual(used, 60)
        self.assertEqual(deferred, 40)
        self.assertEqual(
            _detail_lookup_request_cost(selected[0]),
            1,
        )

    def test_lookup_budget_accounts_for_mixed_id_and_slug_cost_without_exceeding_limit(self):
        rows = [
            {
                "prediction_id": f"mixed-{index}",
                "provider_match_id": f"match-{index}",
                "provider_event": {"lookup_slug": f"slug-{index}"},
            }
            if index % 2 == 0
            else {"prediction_id": f"id-{index}", "provider_match_id": f"match-{index}"}
            for index in range(100)
        ]
        selected, used, deferred = _bounded_detail_candidates_by_lookup_budget(
            rows, 60, rotation=0
        )
        self.assertLessEqual(used, 60)
        self.assertEqual(used, sum(_detail_lookup_request_cost(row) for row in selected))
        self.assertEqual(len(selected), 40)
        self.assertEqual(used, 60)
        self.assertEqual(deferred, 60)

    def test_lookup_budget_rotates_mixed_candidate_batches_without_duplicates(self):
        rows = [
            {"prediction_id": f"p-{index}", "provider_match_id": f"id-{index}"}
            for index in range(100)
        ]
        first, first_used, _ = _bounded_detail_candidates_by_lookup_budget(rows, 20, rotation=0)
        second, second_used, _ = _bounded_detail_candidates_by_lookup_budget(rows, 20, rotation=20)
        self.assertEqual(first_used, 20)
        self.assertEqual(second_used, 20)
        first_ids = {row["prediction_id"] for row in first}
        second_ids = {row["prediction_id"] for row in second}
        self.assertFalse(first_ids & second_ids)


    def test_detail_lookup_budget_handles_small_and_empty_inputs(self):
        rows = [{"prediction_id": "p-1"}]
        self.assertEqual(_bounded_detail_candidates(rows, 30), rows)
        self.assertEqual(_bounded_detail_candidates(rows, 0), [])
        self.assertEqual(_bounded_detail_candidates([], 30), [])




class BoundedResultDateTests(unittest.TestCase):
    def test_recent_dates_stay_selected_while_older_dates_rotate(self):
        days = [date(2026, 1, 1) + timedelta(days=index) for index in range(30)]
        first, first_offset, first_deferred = _bounded_date_candidates(days, 14, rotation=0)
        second, second_offset, second_deferred = _bounded_date_candidates(days, 14, rotation=7)
        self.assertEqual(len(first), 14)
        self.assertEqual(len(second), 14)
        self.assertEqual(first[-7:], days[-7:])
        self.assertEqual(second[-7:], days[-7:])
        self.assertNotEqual(first[:7], second[:7])
        self.assertEqual(first_deferred, 16)
        self.assertEqual(second_deferred, 16)
        self.assertEqual(first_offset, 0)
        self.assertEqual(second_offset, 7)



class SettlementStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.pred_path = root / "predictions.jsonl"
        self.settle_path = root / "settlements.jsonl"
        self.pred_store = PredictionStore(self.pred_path)
        self.store = SettlementStore(self.pred_path, self.settle_path)
        self.now = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def tearDown(self):
        self.temp.cleanup()

    def add_prediction(
        self, sport="football", source_payload=None, *, kickoff=None,
        provider_match_id="id-77", home="Home", away="Away", provider="SportScore",
        competition="League", recorded_at=None, model_version="model-v1",
    ):
        fixture = Fixture(
            sport, home, away, competition, kickoff or self.now + timedelta(hours=2),
            provider, provider_match_id, source_payload or {},
        )
        if sport == "football":
            probs = {"home_win": .5, "draw": .25, "away_win": .25, "btts_yes": .6, "btts_no": .4, "over_2_5": .55, "under_2_5": .45}
        else:
            probs = {"home_win": .6, "away_win": .4, "over_220_5": .55, "under_220_5": .45}
        prediction = ModelPrediction(sport, fixture.identity, model_version, 95, 1.5, 1.0, probs)
        mc = SimulationResult("mc", 10, {"home_win": .5}, {}, 1)
        stress = SimulationResult("stress", 10, {"home_win": .5}, {}, 2)
        boot = SimulationResult("boot", 10, {"home_win": .5}, {}, 3)
        bundle = SimulationBundle(sport, fixture.identity, mc, stress, boot, 4)
        row = self.pred_store.save(
            fixture,
            DataQuality(95, True),
            prediction,
            bundle,
            recorded_at=recorded_at or self.now,
        )
        return fixture, row


    def test_detail_lookup_candidates_respect_the_rolling_result_window(self):
        class ResultAndDetailClient:
            MAX_TEAM_FEED_QUERIES_PER_SPORT = 0
            MAX_DETAIL_LOOKUPS_PER_SPORT = 40

            def __init__(self):
                self.detail_calls = []

            def get_fixtures_range(self, **kwargs):
                return []

            def get_match_details(self, **kwargs):
                self.detail_calls.append(kwargs)
                return {}

        old_kickoff = self.now - timedelta(days=45)
        recent_kickoff = self.now - timedelta(days=2)
        self.add_prediction(
            kickoff=old_kickoff,
            provider_match_id="outside-window",
            recorded_at=old_kickoff - timedelta(hours=1),
            home="Old Home",
            away="Old Away",
        )
        self.add_prediction(
            kickoff=recent_kickoff,
            provider_match_id="inside-window",
            recorded_at=recent_kickoff - timedelta(hours=1),
            home="Recent Home",
            away="Recent Away",
        )
        client = ResultAndDetailClient()

        self.store.reconcile_provider(
            client,
            (self.now - timedelta(days=30)).date().isoformat(),
            self.now.date().isoformat(),
            settled_at=self.now,
        )

        football_stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(football_stats["detail_lookup_candidate_count"], 1)
        self.assertEqual(football_stats["detail_lookup_rows_attempted"], 1)
        self.assertEqual(
            [call.get("match_id") for call in client.detail_calls],
            ["inside-window"],
        )

    def test_reconciliation_feed_calls_are_bounded_to_fourteen_dates_per_sport(self):
        class EmptyResultsClient:
            def __init__(self):
                self.calls = []

            def get_fixtures_range(self, **kwargs):
                self.calls.append(kwargs["start_date"])
                return []

        client = EmptyResultsClient()
        for index in range(20):
            kickoff = self.now - timedelta(days=index + 1)
            self.add_prediction(
                kickoff=kickoff,
                provider_match_id=f"old-{index}",
                recorded_at=kickoff - timedelta(hours=1),
            )
        self.store.reconcile_provider(
            client,
            (self.now - timedelta(days=30)).date().isoformat(),
            self.now.date().isoformat(),
            settled_at=self.now,
        )
        football_stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(len(client.calls), 14)
        self.assertEqual(football_stats["feed_date_candidates"], 20)
        self.assertEqual(football_stats["feed_date_queries"], 14)
        self.assertEqual(football_stats["feed_date_deferred"], 6)

    def test_football_finished_result_settles_markets(self):
        fixture, _ = self.add_prediction()
        result = FootballResult(fixture, 2, 1, "finished", fixture.kickoff + timedelta(hours=2))
        rows = self.store.settle(result, settled_at=fixture.kickoff + timedelta(hours=2, minutes=1))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "SETTLED")
        self.assertTrue(rows[0]["actual_outcomes"]["home_win"])
        self.assertTrue(rows[0]["actual_outcomes"]["btts_yes"])
        self.assertIsNotNone(rows[0]["brier_score_mean_markets"])
        self.assertEqual(len(self.store.list_records()), 1)
        self.assertEqual(self.pred_store.list_records()[0]["status"], "PENDING")

    def test_basketball_finished_result_settles_winner_and_total(self):
        fixture, _ = self.add_prediction("basketball")
        result = BasketballResult(fixture, 115, 110, "finished", fixture.kickoff + timedelta(hours=3))
        rows = self.store.settle(result, settled_at=fixture.kickoff + timedelta(hours=3, minutes=1))
        self.assertTrue(rows[0]["actual_outcomes"]["home_win"])
        self.assertTrue(rows[0]["actual_outcomes"]["over_220_5"])

    def test_exact_provider_identity_accepts_display_metadata_drift(self):
        fixture, _ = self.add_prediction()
        changed = Fixture(
            fixture.sport, "Renamed Home", fixture.away_name, "Renamed League",
            fixture.kickoff + timedelta(minutes=3), fixture.provider,
            fixture.provider_match_id,
        )
        result = FootballResult(
            changed, 2, 1, "finished", fixture.kickoff + timedelta(hours=2)
        )
        rows = self.store.settle(
            result, settled_at=fixture.kickoff + timedelta(hours=2, minutes=1)
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["identity_match_method"], "provider_identity")
        self.assertTrue(rows[0]["provider_identity_verified"])
        self.assertEqual(
            set(rows[0]["event_field_mismatches"]),
            {"home_name", "competition", "kickoff"},
        )

    def test_later_scheduled_duplicate_does_not_veto_earlier_exact_provider_match(self):
        kickoff = self.now + timedelta(hours=2)
        fixture, original = self.add_prediction(
            kickoff=kickoff,
            provider_match_id="reused-provider-id",
            recorded_at=self.now,
        )
        # Another forecast reuses the same provider ID but has a later scheduled
        # kickoff. It must not veto the exact, earlier prediction/result match.
        self.add_prediction(
            kickoff=kickoff + timedelta(hours=1),
            provider_match_id="reused-provider-id",
            recorded_at=self.now + timedelta(minutes=30),
            model_version="model-v2",
        )
        result = FootballResult(
            fixture, 2, 1, "finished", kickoff + timedelta(hours=2)
        )

        rows = self.store.settle(
            result, settled_at=kickoff + timedelta(hours=2, minutes=1)
        )

        self.assertEqual([row["prediction_id"] for row in rows], [original["prediction_id"]])
        self.assertEqual(len(self.store.list_records()), 1)
        self.assertEqual(rows[0]["home_score"], 2)

    def test_prediction_recorded_after_kickoff_is_never_settled(self):
        kickoff = self.now + timedelta(hours=2)
        fixture, row = self.add_prediction(
            kickoff=kickoff,
            provider_match_id="late-recorded-event",
            recorded_at=self.now,
        )
        # Simulate a legacy/corrupted persisted row; the normal PredictionStore
        # already rejects this value at write time.
        row["recorded_at"] = (kickoff + timedelta(minutes=1)).isoformat()
        self.pred_store.path.write_text(
            __import__("json").dumps(row) + "\n",
            encoding="utf-8",
        )
        result = FootballResult(
            fixture, 2, 1, "finished", kickoff + timedelta(hours=2)
        )

        rows = self.store.settle(
            result, settled_at=kickoff + timedelta(hours=2, minutes=1)
        )

        self.assertEqual(rows, [])
        self.assertEqual(self.store.list_records(), [])
        self.assertEqual(
            self.store.last_reconciliation_stats["post_kickoff_recording_skips"],
            1,
        )

    def test_missing_prediction_recorded_at_fails_closed(self):
        kickoff = self.now + timedelta(hours=2)
        fixture, row = self.add_prediction(
            kickoff=kickoff,
            provider_match_id="missing-recorded-at",
            recorded_at=self.now,
        )
        row.pop("recorded_at")
        self.pred_store.path.write_text(
            __import__("json").dumps(row) + "\n",
            encoding="utf-8",
        )
        result = FootballResult(
            fixture, 2, 1, "finished", kickoff + timedelta(hours=2)
        )

        rows = self.store.settle(
            result, settled_at=kickoff + timedelta(hours=2, minutes=1)
        )

        self.assertEqual(rows, [])
        self.assertEqual(self.store.list_records(), [])
        self.assertEqual(
            self.store.last_reconciliation_stats["post_kickoff_recording_skips"],
            1,
        )

    def test_exact_provider_identity_does_not_override_material_reschedule(self):
        fixture, _ = self.add_prediction()
        rescheduled = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name,
            fixture.competition, fixture.kickoff + timedelta(minutes=30),
            fixture.provider, fixture.provider_match_id,
        )
        result = FootballResult(
            rescheduled, 2, 1, "finished", rescheduled.kickoff + timedelta(hours=2)
        )
        rows = self.store.settle(
            result, settled_at=rescheduled.kickoff + timedelta(hours=2, minutes=1)
        )
        self.assertEqual(rows, [])
        self.assertEqual(self.store.list_records(), [])

    def test_provider_identity_cannot_settle_before_saved_prediction_kickoff(self):
        fixture, _ = self.add_prediction()
        earlier_result_fixture = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name,
            fixture.competition, fixture.kickoff - timedelta(hours=1),
            fixture.provider, fixture.provider_match_id,
        )
        verified_at = fixture.kickoff - timedelta(minutes=10)
        result = FootballResult(
            earlier_result_fixture, 2, 1, "finished", verified_at
        )
        rows = self.store.settle(
            result, settled_at=fixture.kickoff - timedelta(minutes=5)
        )
        self.assertEqual(rows, [])
        self.assertEqual(self.store.list_records(), [])

    def test_repeated_reconciliation_is_idempotent(self):
        fixture, _ = self.add_prediction()
        result = FootballResult(fixture, 1, 0, "finished", fixture.kickoff + timedelta(hours=2))
        settled_at = fixture.kickoff + timedelta(hours=2, minutes=1)
        first = self.store.reconcile([result], settled_at=settled_at)
        second = self.store.reconcile([result], settled_at=settled_at)
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [])
        self.assertEqual(len(self.store.list_records()), 1)

    def test_result_before_kickoff_rejected(self):
        fixture, _ = self.add_prediction()
        result = FootballResult(fixture, 1, 0, "finished", fixture.kickoff - timedelta(seconds=1))
        with self.assertRaises(DataValidationError):
            self.store.settle(result, settled_at=fixture.kickoff + timedelta(hours=1))

    def test_different_provider_id_and_wrong_team_does_not_match(self):
        fixture, _ = self.add_prediction()
        wrong = Fixture("football", "Other Home", "Away", "League", fixture.kickoff, "SportScore", "different-provider-id")
        result = FootballResult(wrong, 1, 0, "finished", fixture.kickoff + timedelta(hours=2))
        rows = self.store.settle(result, settled_at=fixture.kickoff + timedelta(hours=2))
        self.assertEqual(rows, [])
        self.assertEqual(self.store.list_records(), [])

    def test_void_is_auditable_and_duplicate_is_rejected(self):
        _, pred = self.add_prediction()
        row = self.store.void(pred["prediction_id"], "Maç resmi olarak iptal edildi.", voided_at=self.now)
        self.assertEqual(row["status"], "VOID")
        with self.assertRaises(PersistenceError):
            self.store.void(pred["prediction_id"], "İkinci kez", voided_at=self.now)

    def test_provider_reconciliation_fetches_both_sports(self):
        fixture, _ = self.add_prediction()
        basketball_fixture, _ = self.add_prediction("basketball")

        class FakeClient:
            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                selected = fixture if sport == "football" else basketball_fixture
                score = {"home": 2, "away": 1} if sport == "football" else {"home": 100, "away": 90}
                return [{
                    "id": selected.provider_match_id,
                    "home": selected.home_name,
                    "away": selected.away_name,
                    "competition": selected.competition,
                    "kickoff": selected.kickoff.isoformat(),
                    "status": "finished",
                    "score": score,
                }]

        rows = self.store.reconcile_provider(
            FakeClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
        )
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(row["result_source"] == "SportScore" for row in rows))
        stats = self.store.last_reconciliation_stats
        self.assertEqual(stats["provider_raw_records"], 2)
        self.assertEqual(stats["accepted_finished_results"], 2)
        self.assertEqual(stats["matched_prediction_fixtures"], 2)
        self.assertEqual(stats["settled_predictions"], 2)
        self.assertEqual(stats["unmatched_finished_results"], 0)
        self.assertEqual(stats["past_predictions_without_result"], 0)
        football_stats = stats["by_sport"]["football"]
        self.assertEqual(football_stats["team_history_parseable_finished_rows"], 0)
        self.assertEqual(football_stats["team_history_identity_mismatch_rows"], 0)
        self.assertEqual(football_stats["team_history_row_status_counts"], {})
        self.assertEqual(football_stats["team_history_row_samples"], [])

    def test_provider_reconciliation_keeps_football_when_basketball_feed_fails(self):
        fixture, _ = self.add_prediction("football")
        self.add_prediction("basketball")

        class PartiallyFailingClient:
            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                if sport == "basketball":
                    raise RuntimeError("simulated basketball provider outage")
                return [{
                    "id": fixture.provider_match_id,
                    "home": fixture.home_name,
                    "away": fixture.away_name,
                    "competition": "EuroLeague",
                    "time": fixture.kickoff.isoformat(),
                    "status": "finished",
                    "home_score": 2,
                    "away_score": 1,
                }]

        rows = self.store.reconcile_provider(
            PartiallyFailingClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "SETTLED")
        self.assertEqual(len(self.store.last_reconciliation_errors), 1)
        self.assertIn("basketball", self.store.last_reconciliation_errors[0])
        self.assertIn("simulated basketball provider outage", self.store.last_reconciliation_errors[0])

    def test_provider_reconciliation_queries_only_pending_prediction_dates(self):
        first, _ = self.add_prediction()
        second, _ = self.add_prediction(
            provider_match_id="id-88",
            kickoff=self.now + timedelta(days=5, hours=2),
            home="Second Home",
            away="Second Away",
        )

        class DateRecordingClient:
            def __init__(self):
                self.calls = []

            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                self.calls.append((sport, start_date, end_date))
                return []

        client = DateRecordingClient()
        rows = self.store.reconcile_provider(
            client,
            "2026-01-01",
            "2026-03-31",
            settled_at=second.kickoff + timedelta(hours=3),
        )

        self.assertEqual(rows, [])
        self.assertEqual(
            client.calls,
            [
                ("football", first.kickoff.date().isoformat(), first.kickoff.date().isoformat()),
                ("football", second.kickoff.date().isoformat(), second.kickoff.date().isoformat()),
            ],
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["feed_date_queries"], 2)
        self.assertEqual(stats["feed_dates_queried"], [
            first.kickoff.date().isoformat(),
            second.kickoff.date().isoformat(),
        ])
        self.assertEqual(
            self.store.last_reconciliation_stats["by_sport"]["basketball"]["pending_past_kickoff_predictions"],
            0,
        )

    def test_strict_event_fallback_settles_when_provider_ids_differ(self):
        fixture, _ = self.add_prediction()
        result_fixture = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name,
            fixture.competition, fixture.kickoff, fixture.provider, "different-provider-id",
        )
        result = FootballResult(
            result_fixture, 2, 1, "finished", fixture.kickoff + timedelta(hours=2)
        )
        rows = self.store.settle(
            result, settled_at=fixture.kickoff + timedelta(hours=2, minutes=1)
        )
        self.assertEqual(len(rows), 1, f"rows={rows!r}; stats={self.store.last_reconciliation_stats!r}; errors={self.store.last_reconciliation_errors!r}")
        self.assertEqual(rows[0]["identity_match_method"], "strict_event_fallback")
        self.assertEqual(rows[0]["fixture_identity"], fixture.identity)
        self.assertEqual(rows[0]["result_provider_match_id"], "different-provider-id")
        self.assertEqual(rows[0]["prediction_provider_match_id"], fixture.provider_match_id)

    def test_pending_event_fallback_is_not_blocked_by_already_settled_provider_identity(self):
        fixture, _ = self.add_prediction()
        first_result = FootballResult(
            fixture, 2, 1, "finished", fixture.kickoff + timedelta(hours=2)
        )
        first_rows = self.store.settle(
            first_result, settled_at=fixture.kickoff + timedelta(hours=2, minutes=1)
        )
        self.assertEqual(len(first_rows), 1)

        second_fixture = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name, fixture.competition,
            fixture.kickoff, fixture.provider, "id-88",
        )
        duplicate = dict(self.pred_store.list_records()[0])
        duplicate["prediction_id"] = "second-model-prediction"
        duplicate["fixture_identity"] = second_fixture.identity
        duplicate["provider_match_id"] = second_fixture.provider_match_id
        duplicate["fixture"] = {
            "sport": second_fixture.sport, "home_name": second_fixture.home_name,
            "away_name": second_fixture.away_name, "competition": second_fixture.competition,
            "kickoff": second_fixture.kickoff.isoformat(), "provider": second_fixture.provider,
            "provider_match_id": second_fixture.provider_match_id, "identity": second_fixture.identity,
        }
        with self.pred_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(duplicate) + "\n")

        rows = self.store.settle(
            first_result, settled_at=fixture.kickoff + timedelta(hours=2, minutes=2)
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["prediction_id"], "second-model-prediction")
        self.assertEqual(rows[0]["identity_match_method"], "strict_event_fallback")
        self.assertFalse(rows[0]["provider_identity_verified"])

    def test_unique_exact_team_and_kickoff_fallback_allows_competition_label_drift(self):
        fixture, _ = self.add_prediction()
        changed_competition = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name, "Localized League",
            fixture.kickoff, fixture.provider, "different-provider-id",
        )
        result = FootballResult(
            changed_competition, 2, 1, "finished", fixture.kickoff + timedelta(hours=2)
        )
        rows = self.store.settle(
            result, settled_at=fixture.kickoff + timedelta(hours=2, minutes=1),
            competition_aliases={"Localized League": "League"},
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["identity_match_method"], "strict_event_fallback")
        self.assertFalse(rows[0]["provider_identity_verified"])
        self.assertEqual(rows[0]["event_field_mismatches"], ["competition"])

    def test_team_and_kickoff_fallback_is_rejected_when_not_unique(self):
        fixture, _ = self.add_prediction()
        second = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name, "Other League",
            fixture.kickoff, fixture.provider, "id-88",
        )
        duplicate = dict(self.pred_store.list_records()[0])
        duplicate["prediction_id"] = "other-prediction-id"
        duplicate["fixture_identity"] = second.identity
        duplicate["provider_match_id"] = second.provider_match_id
        duplicate["competition"] = second.competition
        with self.pred_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(duplicate) + "\n")
        result_fixture = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name, "Third League",
            fixture.kickoff, fixture.provider, "different-provider-id",
        )
        result = FootballResult(
            result_fixture, 2, 1, "finished", fixture.kickoff + timedelta(hours=2)
        )
        self.assertEqual(
            self.store.settle(result, settled_at=fixture.kickoff + timedelta(hours=2)),
            [],
        )

    def test_provider_reconciliation_uses_unique_team_kickoff_when_competition_label_differs(self):
        fixture, _ = self.add_prediction()
        feed_row = {
            "id": "different-provider-id", "home": fixture.home_name,
            "away": fixture.away_name, "competition": "Localized League",
            "start_time": fixture.kickoff.isoformat(), "status": "finished",
            "score": {"home": 2, "away": 1},
        }
        class FakeClient:
            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return [feed_row] if sport == "football" else []
        rows = self.store.reconcile_provider(
            FakeClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
            competition_aliases={"Localized League": "League"},
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["identity_match_method"], "strict_event_fallback")
        stats = self.store.last_reconciliation_stats
        self.assertEqual(stats["strict_event_fallback_fixtures"], 1)
        self.assertEqual(stats["settled_predictions"], 1)

    def test_provider_slug_fallback_requires_exact_slug_tuple_and_kickoff(self):
        metadata = {
            "home_slug": "home-fc", "away_slug": "away-fc",
            "competition_slug": "league-one",
        }
        fixture, _ = self.add_prediction(source_payload=metadata)
        prediction = self.pred_store.list_records()[0]
        prediction["provider_event"] = dict(metadata)
        self.pred_path.write_text(json.dumps(prediction) + "\n", encoding="utf-8")
        result_fixture = Fixture(
            "football", "Renamed Home", "Renamed Away", "Renamed League",
            fixture.kickoff, "SportScore", "different-provider-id",
            {"home_slug": "home-fc", "away_slug": "away-fc",
             "competition_slug": "league-one"},
        )
        result = FootballResult(
            result_fixture, 2, 1, "finished", fixture.kickoff + timedelta(hours=2)
        )
        rows = self.store.settle(
            result, settled_at=fixture.kickoff + timedelta(hours=2, minutes=1)
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["identity_match_method"], "strict_provider_slug_fallback")

    def test_provider_event_link_slug_can_verify_exact_fixture_after_kickoff_drift(self):
        metadata = {
            "home_slug": "home-fc",
            "away_slug": "away-fc",
            "competition_slug": "league-one",
        }
        fixture, _ = self.add_prediction(source_payload=metadata)
        prediction = self.pred_store.list_records()[0]
        prediction["provider_event"] = {
            **metadata,
            "lookup_slug": "away-fc-vs-home-fc",
        }
        self.pred_path.write_text(json.dumps(prediction) + "\n", encoding="utf-8")

        result_kickoff = fixture.kickoff + timedelta(minutes=30)
        result_fixture = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name,
            fixture.competition, result_kickoff, "SportScore", "rescheduled-event-id",
            {
                **metadata,
                "provider_event_lookup_slug": "https://sportscore.com/football/match/away-fc-vs-home-fc",
            },
        )
        result = FootballResult(
            result_fixture, 2, 1, "finished", result_kickoff + timedelta(hours=2)
        )

        rows = self.store.settle(
            result, settled_at=result_kickoff + timedelta(hours=2, minutes=1)
        )

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["identity_match_method"], "strict_provider_event_slug_fallback")
        self.assertFalse(rows[0]["provider_identity_verified"])
        self.assertIn("kickoff", rows[0]["event_field_mismatches"])

    def test_provider_event_link_slug_rejects_other_match_page(self):
        metadata = {
            "home_slug": "home-fc",
            "away_slug": "away-fc",
            "competition_slug": "league-one",
        }
        fixture, _ = self.add_prediction(source_payload=metadata)
        prediction = self.pred_store.list_records()[0]
        prediction["provider_event"] = {
            **metadata,
            "lookup_slug": "away-fc-vs-home-fc",
        }
        self.pred_path.write_text(json.dumps(prediction) + "\n", encoding="utf-8")

        result_kickoff = fixture.kickoff + timedelta(minutes=30)
        result_fixture = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name,
            fixture.competition, result_kickoff, "SportScore", "wrong-page-id",
            {
                **metadata,
                "url": "https://sportscore.com/football/match/another-fixture",
            },
        )
        result = FootballResult(
            result_fixture, 2, 1, "finished", result_kickoff + timedelta(hours=2)
        )
        rows = self.store.settle(
            result, settled_at=result_kickoff + timedelta(hours=2, minutes=1)
        )
        self.assertEqual(rows, [])
        self.assertEqual(self.store.list_records(), [])

    def test_provider_event_link_slug_rejects_kickoff_drift_over_48_hours(self):
        metadata = {
            "home_slug": "home-fc",
            "away_slug": "away-fc",
            "competition_slug": "league-one",
        }
        fixture, _ = self.add_prediction(source_payload=metadata)
        prediction = self.pred_store.list_records()[0]
        prediction["provider_event"] = {
            **metadata,
            "lookup_slug": "away-fc-vs-home-fc",
        }
        self.pred_path.write_text(json.dumps(prediction) + "\n", encoding="utf-8")

        result_kickoff = fixture.kickoff + timedelta(hours=49)
        result_fixture = Fixture(
            fixture.sport, fixture.home_name, fixture.away_name,
            fixture.competition, result_kickoff, "SportScore", "old-same-slug-id",
            {
                **metadata,
                "url": "https://sportscore.com/football/match/away-fc-vs-home-fc",
            },
        )
        result = FootballResult(
            result_fixture, 2, 1, "finished", result_kickoff + timedelta(hours=2)
        )
        rows = self.store.settle(
            result, settled_at=result_kickoff + timedelta(hours=2, minutes=1)
        )
        self.assertEqual(rows, [])
        self.assertEqual(self.store.list_records(), [])

    def test_team_history_url_slug_can_verify_changed_kickoff_without_fuzzy_match(self):
        metadata = {
            "home_slug": "home-fc",
            "away_slug": "away-fc",
            "competition_slug": "league-one",
        }
        fixture, prediction = self.add_prediction(
            source_payload=metadata,
            home="History Home",
            away="History Away",
            competition="History League",
        )
        prediction["provider_event"] = {
            **metadata,
            "lookup_slug": "away-fc-vs-home-fc",
        }
        raw = {
            "home": "History Home",
            "away": "History Away",
            "home_slug": "home-fc",
            "away_slug": "away-fc",
            "competition": "History League",
            "competition_slug": "league-one",
            "time": (fixture.kickoff + timedelta(minutes=30)).isoformat(),
            "url": "https://sportscore.com/football/match/away-fc-vs-home-fc",
            "status": "finished",
            "home_score": "2",
            "away_score": "1",
        }

        result = _team_history_result(
            FootballDataService, "football", raw, [prediction]
        )

        self.assertIsNotNone(result)
        self.assertEqual(result.fixture.provider_match_id, fixture.provider_match_id)
        self.assertEqual((result.home_score, result.away_score), (2, 1))

    def test_reconciliation_filters_unrelated_results_before_identity_resolution(self):
        fixture, _ = self.add_prediction()
        matching = {
            "id": "id-77",
            "home": fixture.home_name,
            "away": fixture.away_name,
            "competition": fixture.competition,
            "start_time": fixture.kickoff.isoformat(),
            "status": "finished",
            "score": {"home": 2, "away": 1},
            "url": "https://sportscore.com/football/event/example",
        }
        unrelated_a = {
            "home": "Different Home", "away": "Different Away",
            "competition": "Other League",
            "start_time": fixture.kickoff.isoformat(),
            "status": "finished", "score": {"home": 4, "away": 0},
        }
        unrelated_b = {
            "home": fixture.home_name, "away": fixture.away_name,
            "competition": fixture.competition,
            "start_time": (fixture.kickoff + timedelta(minutes=1)).isoformat(),
            "status": "finished", "score": {"home": 1, "away": 0},
        }

        class CountingProviderClient:
            def __init__(self):
                self.resolver_calls = []

            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return [unrelated_a, matching, unrelated_b] if sport == "football" else []

            def resolve_fixture_identities(self, sport, rows):
                self.resolver_calls.append((sport, list(rows)))
                return [{**rows[0], "id": "resolved-feed-provider-id"}] if rows else []

        client = CountingProviderClient()
        rows = self.store.reconcile_provider(
            client, "2026-01-01", "2026-01-01",
            settled_at=max(
                fixture.kickoff + timedelta(hours=3),
                datetime.now(timezone.utc),
            ),
        )
        football_resolver_calls = [
            rows for sport, rows in client.resolver_calls if sport == "football"
        ]
        self.assertEqual(
            len(football_resolver_calls), 1,
            msg=json.dumps({
                "resolver_calls_by_sport": client.resolver_calls,
                "saved_prediction": self.pred_store.list_records()[0],
                "reconciliation_stats": self.store.last_reconciliation_stats,
            }, sort_keys=True, default=str),
        )
        self.assertEqual(football_resolver_calls[0][0]["home"], fixture.home_name)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["identity_match_method"], "strict_event_fallback")

        stats = self.store.last_reconciliation_stats
        self.assertEqual(stats["provider_raw_records"], 3)
        self.assertEqual(stats["provider_relevant_records"], 1)
        self.assertEqual(
            stats["provider_irrelevant_records_skipped_before_identity_resolution"], 2
        )
        self.assertEqual(stats["settled_predictions"], 1)

    def test_targeted_team_feed_finds_finished_result_beyond_global_daily_cap(self):
        fixture, _ = self.add_prediction(
            source_payload={
                "home_slug": "home-provider-slug",
                "away_slug": "away-provider-slug",
                "competition_slug": "league-provider-slug",
            }
        )

        class TargetedTeamFeedClient:
            MAX_TEAM_FEED_QUERIES_PER_SPORT = 40
            MAX_DETAIL_LOOKUPS_PER_SPORT = 40

            def __init__(self):
                self.calls = []

            def get_fixtures_range(self, **kwargs):
                self.calls.append(dict(kwargs))
                if kwargs.get("sport") == "football" and kwargs.get("team") == "home-provider-slug":
                    return [{
                        "id": "finished-result-id",
                        "home": fixture.home_name,
                        "away": fixture.away_name,
                        "competition": fixture.competition,
                        "home_slug": "home-provider-slug",
                        "away_slug": "away-provider-slug",
                        "competition_slug": "league-provider-slug",
                        "time": fixture.kickoff.isoformat(),
                        "status": "finished",
                        "score": {"home": 2, "away": 1},
                    }]
                return []

            def get_match_details(self, **kwargs):
                raise AssertionError("An exact targeted-feed result must bypass detail lookup.")

        client = TargetedTeamFeedClient()
        rows = self.store.reconcile_provider(
            client, "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
        )

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["identity_match_method"], "strict_event_fallback")
        targeted_calls = [call for call in client.calls if call.get("team")]
        self.assertEqual(
            {(call["team"], call["start_date"], call["end_date"]) for call in targeted_calls},
            {("home-provider-slug", "2026-01-01", "2026-01-01"),
             ("away-provider-slug", "2026-01-01", "2026-01-01")},
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["team_feed_query_candidates"], 2)
        self.assertEqual(stats["team_feed_queries"], 2)
        self.assertEqual(stats["accepted_finished_feed_results"], 1)
        self.assertEqual(stats["settled_predictions"], 1)

    def test_targeted_team_feed_never_settles_wrong_opponent(self):
        fixture, _ = self.add_prediction(
            source_payload={
                "home_slug": "home-provider-slug",
                "away_slug": "away-provider-slug",
                "competition_slug": "league-provider-slug",
            }
        )

        class WrongOpponentFeedClient:
            MAX_TEAM_FEED_QUERIES_PER_SPORT = 40

            def get_fixtures_range(self, **kwargs):
                if kwargs.get("team") == "home-provider-slug":
                    return [{
                        "id": "wrong-event-id",
                        "home": fixture.home_name,
                        "away": "Different Opponent",
                        "competition": fixture.competition,
                        "time": fixture.kickoff.isoformat(),
                        "status": "finished",
                        "score": {"home": 8, "away": 0},
                    }]
                return []

        rows = self.store.reconcile_provider(
            WrongOpponentFeedClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
        )
        self.assertEqual(rows, [])
        self.assertEqual(self.store.list_records(), [])
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["accepted_finished_feed_results"], 0)
        self.assertEqual(stats["settled_predictions"], 0)

    def test_provider_detail_lookup_classifies_same_id_future_kickoff_as_rescheduled(self):
        fixture, _ = self.add_prediction()

        class RescheduledClient:
            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return []

            def get_match_details(self, *, sport, match_id=None, slug=None, max_retries=None, timeout=None):
                return {"match": {
                    "id": fixture.provider_match_id,
                    "home": fixture.home_name,
                    "away": fixture.away_name,
                    "competition": fixture.competition,
                    "time": (fixture.kickoff + timedelta(days=30)).isoformat(),
                    "status": "upcoming",
                    "status_text": "To be determined",
                    "home_score": None,
                    "away_score": None,
                }}

        rows = self.store.reconcile_provider(
            RescheduledClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(days=31),
        )
        self.assertEqual(rows, [])
        stats = self.store.last_reconciliation_stats
        self.assertEqual(stats["detail_lookup_not_finished"], 1)
        self.assertEqual(stats["detail_lookup_mismatch"], 0)
        self.assertEqual(stats["detail_lookup_rescheduled"], 1)
        self.assertEqual(stats["detail_nonstarted_statuses"], 1)
        self.assertEqual(stats["by_sport"]["football"]["detail_status_text_counts"], {
            "To be determined": 1,
        })

    def test_provider_detail_lookup_rejects_finished_result_after_material_reschedule(self):
        fixture, _ = self.add_prediction()

        class FinishedRescheduledClient:
            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return []

            def get_match_details(self, *, sport, match_id=None, slug=None, max_retries=None, timeout=None):
                return {"match": {
                    "id": fixture.provider_match_id,
                    "home": fixture.home_name,
                    "away": fixture.away_name,
                    "competition": fixture.competition,
                    "time": (fixture.kickoff + timedelta(days=30)).isoformat(),
                    "status": "finished",
                    "status_text": "FT",
                    "home_score": 2,
                    "away_score": 1,
                }}

        rows = self.store.reconcile_provider(
            FinishedRescheduledClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(days=31),
        )
        self.assertEqual(rows, [])
        stats = self.store.last_reconciliation_stats
        self.assertEqual(stats["detail_lookup_matched"], 0)
        self.assertGreaterEqual(stats["detail_lookup_mismatch"], 1)
        self.assertEqual(stats["settled_predictions"], 0)
        self.assertEqual(self.store.list_records(), [])

    def test_provider_detail_lookup_does_not_trust_conflicting_finished_status_text(self):
        fixture, _ = self.add_prediction(
            source_payload={
                "url": "https://sportscore.com/football/match/home-vs-away/lookupslug",
            }
        )

        class ConflictingStatusClient:
            def __init__(self):
                self.calls = []

            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return []

            def get_match_details(self, *, sport, match_id=None, slug=None, max_retries=None, timeout=None):
                self.calls.append({"match_id": match_id, "slug": slug})
                return {"match": {
                    "id": fixture.provider_match_id,
                    "home": fixture.home_name,
                    "away": fixture.away_name,
                    "competition": fixture.competition,
                    "time": fixture.kickoff.isoformat(),
                    "status": "upcoming",
                    "status_text": "Finished",
                    "home_score": 2,
                    "away_score": 1,
                }}

        client = ConflictingStatusClient()
        rows = self.store.reconcile_provider(
            client, "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
        )
        self.assertEqual(rows, [])
        self.assertEqual(len(client.calls), 1)
        self.assertEqual(client.calls[0]["match_id"], fixture.provider_match_id)
        self.assertIsNone(client.calls[0]["slug"])
        stats = self.store.last_reconciliation_stats
        self.assertEqual(stats["detail_lookup_not_finished"], 1)
        self.assertEqual(stats["detail_status_conflicts"], 1)
        self.assertEqual(stats["by_sport"]["football"]["detail_status_text_counts"], {"Finished": 1})
        self.assertEqual(stats["settled_predictions"], 0)

    def test_provider_detail_lookup_rejects_wrong_future_event_identity(self):
        fixture, _ = self.add_prediction()

        class WrongEventClient:
            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return []

            def get_match_details(self, *, sport, match_id=None, slug=None, max_retries=None, timeout=None):
                return {"match": {
                    "id": "different-provider-id",
                    "home": fixture.home_name,
                    "away": fixture.away_name,
                    "competition": fixture.competition,
                    "time": (fixture.kickoff + timedelta(days=30)).isoformat(),
                    "status": "upcoming",
                    "status_text": "Not started",
                    "home_score": None,
                    "away_score": None,
                }}

        rows = self.store.reconcile_provider(
            WrongEventClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(days=31),
        )
        self.assertEqual(rows, [])
        stats = self.store.last_reconciliation_stats
        self.assertEqual(stats["detail_lookup_mismatch"], 1)
        self.assertEqual(stats["detail_lookup_not_finished"], 0)
        self.assertEqual(stats["detail_lookup_rescheduled"], 0)

    def test_finished_feed_match_is_removed_before_detail_batch_selection(self):
        fixture, _ = self.add_prediction()

        class FeedMatchClient:
            MAX_DETAIL_LOOKUPS_PER_SPORT = 40

            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                if sport != "football":
                    return []
                return [{
                    "id": "finished-feed-id",
                    "home": fixture.home_name,
                    "away": fixture.away_name,
                    "competition": fixture.competition,
                    "time": fixture.kickoff.isoformat(),
                    "status": "finished",
                    "home_score": 1,
                    "away_score": 0,
                }]

            def get_match_details(self, **kwargs):
                raise AssertionError("A feed-matched prediction must not spend detail budget")

        rows = self.store.reconcile_provider(
            FeedMatchClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
        )
        self.assertEqual(len(rows), 1)
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["detail_lookup_candidate_count"], 0)
        self.assertEqual(stats["detail_lookup_rows_attempted"], 0)
        self.assertEqual(stats["detail_lookup_attempted"], 0)
        self.assertEqual(stats["detail_lookup_deferred_predictions"], 0)

    def test_provider_detail_lookup_settles_when_range_feed_omits_prediction(self):
        fixture, _ = self.add_prediction()

        class DetailClient:
            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return []

            def get_match_details(self, *, sport, match_id=None, slug=None, max_retries=None, timeout=None):
                if sport != "football" or match_id != fixture.provider_match_id:
                    raise RuntimeError("detail not found")
                return {"match": {
                    "id": "detail-provider-id", "home": fixture.home_name,
                    "away": fixture.away_name, "competition": fixture.competition,
                    "time": fixture.kickoff.isoformat(), "status": "finished",
                    "home_score": 2, "away_score": 1,
                }}

        rows = self.store.reconcile_provider(
            DetailClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["identity_match_method"], "strict_event_fallback")
        stats = self.store.last_reconciliation_stats
        self.assertEqual(stats["detail_lookup_matched"], 1)
        self.assertEqual(stats["accepted_finished_feed_results"], 0)
        self.assertEqual(stats["accepted_finished_detail_results"], 1)
        self.assertEqual(stats["accepted_finished_results"], 1)
        self.assertEqual(stats["settled_predictions"], 1)
        self.assertEqual(stats["settlement_validation_errors"], 0)
        self.assertEqual(stats["matched_prediction_fixtures"], 1)
        self.assertEqual(stats["unmatched_finished_results"], 0)
        self.assertEqual(stats["past_predictions_without_result"], 0)

    def test_reconciliation_uses_provider_declared_40_lookup_budget(self):
        for index in range(45):
            self.add_prediction(
                kickoff=self.now + timedelta(hours=1),
                provider_match_id=f"provider-{index}",
                home=f"Home {index}",
                away=f"Away {index}",
            )

        class BudgetClient:
            MAX_DETAIL_LOOKUPS_PER_SPORT = 40

            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return []

            def get_match_details(self, *, sport, match_id=None, slug=None,
                                  max_retries=None, timeout=None, max_slot_wait=None):
                return {"match": {}}

        self.store.reconcile_provider(
            BudgetClient(), "2026-01-01", "2026-01-01",
            settled_at=self.now + timedelta(hours=2),
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["detail_lookup_budget"], 40)
        self.assertEqual(stats["detail_lookup_candidate_count"], 40)
        self.assertEqual(stats["detail_lookup_rows_attempted"], 40)
        self.assertEqual(stats["detail_lookup_attempted"], 40)
        self.assertEqual(stats["detail_lookup_deferred_predictions"], 5)


    def test_reconciliation_honors_90_team_feed_query_budget(self):
        for index in range(65):
            self.add_prediction(
                kickoff=self.now + timedelta(hours=1),
                provider_match_id=f"team-budget-provider-{index}",
                home=f"Team Home {index}",
                away=f"Team Away {index}",
                source_payload={
                    "home_slug": f"home-slug-{index}",
                    "away_slug": f"away-slug-{index}",
                },
            )

        class TeamFeedBudgetClient:
            MAX_TEAM_FEED_QUERIES_PER_SPORT = 90
            MAX_DETAIL_LOOKUPS_PER_SPORT = 0

            def __init__(self):
                self.team_calls = []

            def get_fixtures_range(self, **kwargs):
                if kwargs.get("team"):
                    self.team_calls.append(kwargs["team"])
                return []

        client = TeamFeedBudgetClient()
        self.store.reconcile_provider(
            client, "2026-01-01", "2026-01-01",
            settled_at=self.now + timedelta(hours=3),
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["team_feed_query_candidates"], 130)
        self.assertEqual(stats["team_feed_queries"], 90)
        self.assertEqual(stats["team_feed_deferred_queries"], 40)
        self.assertEqual(len(client.team_calls), 90)

    def test_reconciliation_honors_45_team_history_query_budget(self):
        for index in range(50):
            self.add_prediction(
                kickoff=self.now + timedelta(hours=1),
                provider_match_id=f"history-budget-provider-{index}",
                home=f"History Home {index}",
                away=f"History Away {index}",
                source_payload={
                    "home_slug": f"history-home-slug-{index}",
                    "away_slug": f"history-away-slug-{index}",
                    "competition_slug": "history-league",
                },
            )

        class TeamHistoryBudgetClient:
            MAX_TEAM_FEED_QUERIES_PER_SPORT = 0
            MAX_TEAM_HISTORY_QUERIES_PER_SPORT = 45

            def __init__(self):
                self.history_calls = []

            def get_fixtures_range(self, **kwargs):
                return []

            def get_team_matches(self, sport, slug, limit):
                self.history_calls.append((sport, slug, limit))
                return {"matches": []}

        client = TeamHistoryBudgetClient()
        self.store.reconcile_provider(
            client, "2026-01-01", "2026-01-01",
            settled_at=self.now + timedelta(hours=3),
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["team_history_query_candidates"], 50)
        self.assertEqual(stats["team_history_queries"], 45)
        self.assertEqual(stats["team_history_deferred_queries"], 5)
        self.assertEqual(len(client.history_calls), 45)


    def test_reconciliation_honors_60_detail_lookup_budget(self):
        for index in range(65):
            self.add_prediction(
                kickoff=self.now + timedelta(hours=1),
                provider_match_id=f"detail-budget-provider-{index}",
                home=f"Detail Home {index}",
                away=f"Detail Away {index}",
            )

        class DetailBudgetClient:
            MAX_TEAM_FEED_QUERIES_PER_SPORT = 0
            MAX_DETAIL_LOOKUPS_PER_SPORT = 60

            def __init__(self):
                self.detail_calls = []

            def get_fixtures_range(self, **kwargs):
                return []

            def get_match_details(self, *, sport, match_id=None, slug=None,
                                  max_retries=None, timeout=None, max_slot_wait=None):
                self.detail_calls.append(match_id or slug)
                return {}

        client = DetailBudgetClient()
        self.store.reconcile_provider(
            client, "2026-01-01", "2026-01-01",
            settled_at=self.now + timedelta(hours=3),
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["detail_lookup_budget"], 60)
        self.assertEqual(stats["detail_lookup_candidate_count"], 60)
        self.assertEqual(stats["detail_lookup_rows_attempted"], 60)
        self.assertEqual(stats["detail_lookup_attempted"], 60)
        self.assertEqual(stats["detail_lookup_deferred_predictions"], 5)
        self.assertEqual(len(client.detail_calls), 60)



    def test_reconciliation_reserves_two_requests_when_both_id_and_page_slug_exist(self):
        for index in range(65):
            self.add_prediction(
                kickoff=self.now + timedelta(hours=1),
                provider_match_id=f"slug-budget-provider-{index}",
                home=f"Slug Home {index}",
                away=f"Slug Away {index}",
                source_payload={
                    "home_slug": f"slug-home-{index}",
                    "away_slug": f"slug-away-{index}",
                    "competition_slug": "slug-budget-league",
                    "url": (
                        "https://sportscore.com/football/match/"
                        f"slug-home-{index}-vs-slug-away-{index}/"
                    ),
                },
            )

        class SlugDetailBudgetClient:
            MAX_TEAM_FEED_QUERIES_PER_SPORT = 0
            MAX_DETAIL_LOOKUPS_PER_SPORT = 60

            def __init__(self):
                self.detail_calls = []

            def get_fixtures_range(self, **kwargs):
                return []

            def get_match_details(self, *, sport, match_id=None, slug=None,
                                  max_retries=None, timeout=None, max_slot_wait=None):
                self.detail_calls.append(("id", match_id) if match_id else ("slug", slug))
                return {}

        client = SlugDetailBudgetClient()
        self.store.reconcile_provider(
            client, "2026-01-01", "2026-01-01",
            settled_at=self.now + timedelta(hours=3),
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["detail_lookup_budget"], 60)
        self.assertEqual(stats["detail_lookup_candidate_count"], 30)
        self.assertEqual(stats["detail_lookup_rows_attempted"], 30)
        self.assertEqual(stats["detail_lookup_attempted"], 60)
        self.assertEqual(stats["detail_lookup_deferred_predictions"], 35)
        self.assertEqual(len(client.detail_calls), 60)
        self.assertEqual(
            sum(1 for mode, _ in client.detail_calls if mode == "slug"), 30
        )
        self.assertEqual(
            sum(1 for mode, _ in client.detail_calls if mode == "id"), 30
        )

    def test_iddaa_sourced_predictions_are_not_sent_to_sportscore_detail_endpoint(self):
        fixture, _ = self.add_prediction(provider="iddaa.com", provider_match_id="iddaa-event-123")

        class IdOnlyClient:
            MAX_DETAIL_LOOKUPS_PER_SPORT = 40

            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return []

            def get_match_details(self, **kwargs):
                raise AssertionError("iddaa.com event IDs must not be queried as SportScore IDs")

        self.store.reconcile_provider(
            IdOnlyClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=2),
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["detail_lookup_attempted"], 0)
        self.assertEqual(stats["detail_lookup_skipped_non_sportscore_predictions"], 1)

    def test_iddaa_prediction_can_settle_from_exact_finished_feed_without_detail_lookup(self):
        fixture, _ = self.add_prediction(
            provider="iddaa.com", provider_match_id="iddaa-event-123",
            competition="Euroleague",
        )

        class FeedOnlyClient:
            MAX_DETAIL_LOOKUPS_PER_SPORT = 40

            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                if sport != "football":
                    return []
                return [{
                    "id": "sportscore-finished-123",
                    "home": fixture.home_name,
                    "away": fixture.away_name,
                    "competition": "EuroLeague",
                    "start_time": fixture.kickoff.isoformat(),
                    "status": "finished",
                    "home_score": 2,
                    "away_score": 1,
                }]

            def get_match_details(self, **kwargs):
                raise AssertionError("iddaa event IDs must not be sent to SportScore details")

        rows = self.store.reconcile_provider(
            FeedOnlyClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
            competition_aliases={"EuroLeague": "Euroleague"},
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "SETTLED")
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["detail_lookup_attempted"], 0)
        self.assertEqual(stats["detail_lookup_skipped_non_sportscore_predictions"], 1)

    def test_rate_limited_detail_queue_defers_remaining_predictions_without_failure(self):
        fixture, _ = self.add_prediction()

        class DeferredQueueError(Exception):
            defer_remaining_detail_lookups = True

        class DeferredClient:
            supports_bounded_detail_wait = True

            def get_fixtures_range(self, *, sport, start_date, end_date, status, limit_per_day):
                return []

            def get_match_details(self, *, sport, match_id=None, slug=None,
                                  max_retries=None, timeout=None, max_slot_wait=None):
                raise DeferredQueueError("request queue saturated")

        rows = self.store.reconcile_provider(
            DeferredClient(), "2026-01-01", "2026-01-01",
            settled_at=fixture.kickoff + timedelta(hours=3),
        )
        self.assertEqual(rows, [])
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["detail_lookup_attempted"], 1)
        self.assertEqual(stats["detail_lookup_deferred_predictions"], 1)
        self.assertTrue(stats["detail_lookup_queue_exhausted"])
        self.assertEqual(stats["detail_lookup_failed"], 0)

    def test_team_history_backfill_settles_exact_finished_matches_for_both_sports(self):
        for sport, home_score, away_score in (
            ("football", 2, 1),
            ("basketball", 108, 101),
        ):
            with self.subTest(sport=sport):
                home = "History Home"
                away = "History Away"
                competition = "History League"
                kickoff = self.now - timedelta(hours=3)
                fixture, prediction_row = self.add_prediction(
                    sport,
                    source_payload={
                        "home_slug": "history-home",
                        "away_slug": "history-away",
                        "competition_slug": "history-league",
                    },
                    kickoff=kickoff,
                    recorded_at=kickoff - timedelta(hours=1),
                    provider_match_id=f"upcoming-{sport}-id",
                    home=home,
                    away=away,
                    competition=competition,
                )
                # Live SportScore team-history rows omit match IDs. The
                # reconciler must reuse the ID from the one exact saved fixture.
                history_row = {
                    "home": home,
                    "away": away,
                    "home_slug": "history-home",
                    "away_slug": "history-away",
                    "competition": competition,
                    "competition_slug": "history-league",
                    "time": kickoff.isoformat(),
                    "status": "finished",
                    "home_score": str(home_score),
                    "away_score": str(away_score),
                }

                class TeamHistoryClient:
                    MAX_TEAM_HISTORY_QUERIES_PER_SPORT = 10

                    def __init__(self):
                        self.calls = []

                    def get_fixtures_range(self, **kwargs):
                        return []

                    def get_match_details(self, **kwargs):
                        return {}

                    def get_team_matches(self, requested_sport, slug, limit):
                        self.calls.append((requested_sport, slug, limit))
                        return {"matches": [history_row] if slug == "history-home" else []}

                client = TeamHistoryClient()
                settled_rows = self.store.reconcile_provider(
                    client,
                    (kickoff - timedelta(days=1)).date().isoformat(),
                    self.now.date().isoformat(),
                    settled_at=self.now,
                )

                self.assertEqual(len(settled_rows), 1)
                self.assertEqual(settled_rows[0]["prediction_id"], prediction_row["prediction_id"])
                self.assertEqual(settled_rows[0]["status"], "SETTLED")
                self.assertEqual(
                    (settled_rows[0]["home_score"], settled_rows[0]["away_score"]),
                    (home_score, away_score),
                )
                stats = self.store.last_reconciliation_stats["by_sport"][sport]
                self.assertEqual(stats["team_history_query_candidates"], 1)
                self.assertEqual(stats["team_history_queries"], 1)
                self.assertEqual(stats["team_history_verified_results"], 1)
                self.assertEqual(stats["team_history_results_added"], 1)
                self.assertEqual(len(client.calls), 1)

    def test_team_history_without_id_is_rejected_when_saved_fixture_identity_is_ambiguous(self):
        kickoff = self.now - timedelta(hours=3)
        source = {
            "home_slug": "history-home",
            "away_slug": "history-away",
            "competition_slug": "history-league",
        }
        _, prediction_row = self.add_prediction(
            "football", source_payload=source, kickoff=kickoff,
            recorded_at=kickoff - timedelta(hours=1),
            provider_match_id="saved-fixture-id-1",
            home="History Home", away="History Away", competition="History League",
        )
        duplicate_identity = "sportscore:football:saved-fixture-id-2"
        ambiguous_prediction = {
            **prediction_row,
            "provider_match_id": "saved-fixture-id-2",
            "fixture_identity": duplicate_identity,
        }
        history_row = {
            "home": "History Home", "away": "History Away",
            "home_slug": "history-home", "away_slug": "history-away",
            "competition": "History League", "competition_slug": "history-league",
            "time": kickoff.isoformat(), "status": "finished",
            "home_score": "2", "away_score": "1",
        }

        result = _team_history_result(
            FootballDataService,
            "football",
            history_row,
            [prediction_row, ambiguous_prediction],
        )
        self.assertIsNone(result)

    def test_team_history_event_url_slug_fallback_survives_display_identity_pruning(self):
        kickoff = self.now - timedelta(hours=3)
        metadata = {
            "home_slug": "history-home",
            "away_slug": "history-away",
            "competition_slug": "history-league",
        }
        fixture, prediction = self.add_prediction(
            "football",
            source_payload=metadata,
            kickoff=kickoff,
            recorded_at=kickoff - timedelta(hours=1),
            provider_match_id="saved-event-page-id",
            home="History Home",
            away="History Away",
            competition="History League",
        )
        prediction["provider_event"] = {
            **metadata,
            "lookup_slug": "history-away-vs-history-home",
        }
        self.pred_path.write_text(json.dumps(prediction) + "\n", encoding="utf-8")

        # Display names/competition have drifted and kickoff moved by 30 minutes.
        # The immutable event page and entity slugs still identify the same match.
        history_row = {
            "home": "History Home Club",
            "away": "History Away Club",
            "home_slug": "history-home",
            "away_slug": "history-away",
            "competition": "Renamed History League",
            "competition_slug": "history-league",
            "time": (kickoff + timedelta(minutes=30)).isoformat(),
            "url": "https://sportscore.com/football/match/history-away-vs-history-home",
            "status": "finished",
            "home_score": "2",
            "away_score": "1",
        }

        class EventPageTeamHistoryClient:
            MAX_TEAM_HISTORY_QUERIES_PER_SPORT = 10

            def get_fixtures_range(self, **kwargs):
                return []

            def get_match_details(self, **kwargs):
                return {}

            def get_team_matches(self, requested_sport, slug, limit):
                return {"matches": [history_row] if slug == "history-home" else []}

        settled = self.store.reconcile_provider(
            EventPageTeamHistoryClient(),
            (kickoff - timedelta(days=1)).date().isoformat(),
            self.now.date().isoformat(),
            settled_at=self.now,
        )

        self.assertEqual(len(settled), 1)
        self.assertEqual(settled[0]["prediction_id"], prediction["prediction_id"])
        self.assertEqual(settled[0]["identity_match_method"], "strict_provider_event_slug_fallback")
        self.assertEqual((settled[0]["home_score"], settled[0]["away_score"]), (2, 1))
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["team_history_finished_rows_with_event_slug_candidates"], 1)
        self.assertEqual(stats["team_history_finished_rows_with_event_slug_resolved"], 1)
        self.assertEqual(stats["team_history_finished_rows_with_event_slug_unresolved"], 0)

    def test_team_history_backfill_matches_legacy_prediction_without_saved_slug_by_exact_team_name(self):
        target_kickoff = self.now - timedelta(hours=3)
        anchor_kickoff = target_kickoff - timedelta(days=1)
        anchor_fixture, _ = self.add_prediction(
            "football",
            source_payload={
                "home_slug": "history-home",
                "away_slug": "anchor-opponent",
                "competition_slug": "history-league",
            },
            kickoff=anchor_kickoff,
            recorded_at=anchor_kickoff - timedelta(hours=1),
            provider_match_id="anchor-fixture-id",
            home="History Home",
            away="Anchor Opponent",
            competition="History League",
        )
        _, legacy_prediction = self.add_prediction(
            "football",
            source_payload={},
            kickoff=target_kickoff,
            recorded_at=target_kickoff - timedelta(hours=1),
            provider_match_id="legacy-fixture-id",
            home="History Home",
            away="History Away",
            competition="History League",
        )
        history_row = {
            "id": "finished-legacy-fixture",
            "home": "History Home",
            "away": "History Away",
            "competition": "History League",
            "kickoff": target_kickoff.isoformat(),
            "status": "finished",
            "home_score": 2,
            "away_score": 0,
        }

        class LegacyTeamHistoryClient:
            MAX_TEAM_HISTORY_QUERIES_PER_SPORT = 10

            def __init__(self):
                self.calls = []

            def get_fixtures_range(self, **kwargs):
                return []

            def get_match_details(self, **kwargs):
                return {}

            def get_team_matches(self, requested_sport, slug, limit):
                self.calls.append((requested_sport, slug, limit))
                return {"matches": [history_row] if slug == "history-home" else []}

        client = LegacyTeamHistoryClient()
        rows = self.store.reconcile_provider(
            client,
            (target_kickoff - timedelta(days=1)).date().isoformat(),
            self.now.date().isoformat(),
            settled_at=self.now,
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["prediction_id"], legacy_prediction["prediction_id"])
        self.assertEqual(rows[0]["status"], "SETTLED")
        self.assertEqual(
            (rows[0]["home_score"], rows[0]["away_score"]),
            (2, 0),
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["football"]
        self.assertEqual(stats["team_history_query_candidates"], 1)
        self.assertEqual(stats["team_history_queries"], 1)
        self.assertEqual(stats["team_history_verified_results"], 1)
        self.assertEqual(stats["team_history_results_added"], 1)
        self.assertEqual(stats["team_history_finished_rows_with_score_pair"], 1)
        self.assertEqual(stats["team_history_finished_rows_without_score_pair"], 0)
        self.assertEqual(
            stats["team_history_finished_rows_with_exact_candidates_unresolved"],
            0,
        )
        self.assertEqual(
            stats["team_history_finished_kickoff_min"],
            target_kickoff.isoformat(),
        )
        self.assertEqual(
            stats["team_history_finished_kickoff_max"],
            target_kickoff.isoformat(),
        )
        self.assertEqual(len(client.calls), 1)
        # The slug-bearing anchor prediction remains pending: its teams and
        # kickoff do not match the verified historical result.
        self.assertEqual(stats["unsettled_past_predictions"], 1)

    def test_team_history_backfill_rejects_non_finished_rows_even_when_scores_exist(self):
        kickoff = self.now - timedelta(hours=3)
        self.add_prediction(
            "basketball",
            source_payload={
                "home_slug": "history-home",
                "away_slug": "history-away",
                "competition_slug": "history-league",
            },
            kickoff=kickoff,
            recorded_at=kickoff - timedelta(hours=1),
            provider_match_id="upcoming-basketball-id",
            home="History Home",
            away="History Away",
            competition="History League",
        )

        class NotFinishedTeamHistoryClient:
            def get_fixtures_range(self, **kwargs):
                return []

            def get_match_details(self, **kwargs):
                return {}

            def get_team_matches(self, requested_sport, slug, limit):
                return {"matches": [{
                    "id": "not-finished-id",
                    "home": "History Home",
                    "away": "History Away",
                    "competition": "History League",
                    "kickoff": kickoff.isoformat(),
                    "status": "upcoming",
                    "home_score": 108,
                    "away_score": 101,
                }]}

        settled_rows = self.store.reconcile_provider(
            NotFinishedTeamHistoryClient(),
            (kickoff - timedelta(days=1)).date().isoformat(),
            self.now.date().isoformat(),
            settled_at=self.now,
        )
        stats = self.store.last_reconciliation_stats["by_sport"]["basketball"]
        self.assertEqual(settled_rows, [])
        self.assertEqual(stats["team_history_verified_results"], 0)
        self.assertEqual(stats["team_history_results_added"], 0)
        self.assertEqual(stats["unsettled_past_predictions"], 1)

    def test_no_matching_prediction_returns_empty(self):
        fixture = Fixture("football", "Home", "Away", "League", self.now + timedelta(hours=1), "SportScore", "no-prediction")
        result = FootballResult(fixture, 0, 0, "finished", fixture.kickoff + timedelta(hours=2))
        self.assertEqual(self.store.settle(result, settled_at=fixture.kickoff + timedelta(hours=2)), [])


if __name__ == "__main__":
    unittest.main()
