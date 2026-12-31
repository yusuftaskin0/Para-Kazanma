"""Contract and settlement tests for iddaa.com detail and result feeds."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
from unittest.mock import Mock

import pytest

from scripts.engine.data.iddaa_com import IddaaComClient
from scripts.engine.data.iddaa_results import IddaaComResultsProvider
from scripts.engine.errors import DataSourceError, DataValidationError
from scripts.engine.models.common import ModelPrediction
from scripts.engine.schemas import DataQuality, Fixture
from scripts.engine.simulation.common import SimulationBundle, SimulationResult
from scripts.engine.storage.predictions import PredictionStore
from scripts.engine.storage.settlements import SettlementStore


NOW = datetime(2026, 12, 23, 20, 0, tzinfo=timezone.utc)


def _session(payload):
    session = Mock()
    response = Mock()
    response.status_code = 200
    response.json.return_value = payload
    session.get.return_value = response
    return session


def _prediction(event_id="9001", *, sport="football", home="Home FC", away="Away FC",
                competition="Test League", kickoff="2026-12-23T17:00:00+00:00"):
    return {
        "prediction_id": f"prediction-{event_id}-{home}",
        "provider": "SportScore",
        "provider_match_id": "sportscore-55",
        "provider_event": {"iddaa_event_id": event_id},
        "sport": sport,
        "home_name": home,
        "away_name": away,
        "competition": competition,
        "kickoff": kickoff,
    }


class FakeResultsClient:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def get_live_results(self, sport_id, day):
        self.calls.append((sport_id, day))
        return self.responses.get((sport_id, day.isoformat()), {})


def test_iddaa_event_details_use_exact_id_and_validate_contract():
    session = _session({
        "isSuccess": True,
        "data": {"i": 9001, "mbc": 1, "m": [{"t": 1, "st": 1, "o": []}]},
    })
    client = IddaaComClient(session=session, max_retries=0)

    detail = client.get_event_details("9001")

    assert detail["i"] == 9001
    session.get.assert_called_once_with(
        "https://sportsbookv2.iddaa.com/sportsbook/event/9001",
        params={},
        timeout=15,
    )


def test_iddaa_event_details_reject_mismatched_id_and_unsafe_path():
    client = IddaaComClient(
        session=_session({"isSuccess": True, "data": {"i": 9002, "m": []}}),
        max_retries=0,
    )
    with pytest.raises(DataSourceError):
        client.get_event_details("9001")

    other = IddaaComClient(session=_session({}), max_retries=0)
    with pytest.raises(DataValidationError):
        other.get_event_details("../9001")


def test_iddaa_live_results_uses_statistics_endpoint_and_checks_shape():
    session = _session({
        "isSuccess": True,
        "data": {"sc": {"9001": {"s": 6, "ht": {"c": 2}, "at": {"c": 1}}}},
    })
    client = IddaaComClient(session=session, max_retries=0)

    records = client.get_live_results(1, "2026-12-23")

    assert records["9001"]["s"] == 6
    session.get.assert_called_once_with(
        "https://statisticsv2.iddaa.com/live-results",
        params={"sportId": 1, "date": "2026-12-23"},
        timeout=15,
    )


def test_iddaa_live_results_http_error_includes_bounded_provider_diagnostic():
    session = _session({})
    response = session.get.return_value
    response.status_code = 400
    response.text = "  Invalid date range\n  for sportId=2  "
    client = IddaaComClient(session=session, max_retries=0)

    with pytest.raises(DataSourceError, match="HTTP 400.*Invalid date range for sportId=2"):
        client.get_live_results(2, "2026-12-26")


def test_iddaa_live_results_reject_invalid_sport_and_missing_score_map():
    client = IddaaComClient(session=_session({
        "isSuccess": True, "data": {"unexpected": {}}
    }), max_retries=0)
    with pytest.raises(DataValidationError):
        client.get_live_results(True, "2026-12-23")
    with pytest.raises(DataSourceError):
        client.get_live_results(1, "2026-12-23")


def test_result_provider_accepts_only_exact_linked_terminal_results():
    event = _prediction()
    client = FakeResultsClient({
        (1, "2026-12-23"): {
            "9001": {"s": 6, "ht": {"c": 2, "ht": 1}, "at": {"c": 1, "ht": 0}},
            "not-linked": {"s": 6, "ht": {"c": 9}, "at": {"c": 0}},
        }
    })

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [event], start_date="2026-12-23", end_date="2026-12-23", now=NOW
    )

    assert len(results) == 1
    assert results[0].fixture.provider == "iddaa.com"
    assert results[0].fixture.provider_match_id == "9001"
    assert (results[0].home_score, results[0].away_score) == (2, 1)
    assert stats["accepted_finished_results"] == 1
    assert stats["unmatched_finished_results"] == 0
    assert client.calls == [(1, datetime(2026, 12, 23).date())]


def test_result_provider_rejects_nonterminal_and_incomplete_scores():
    client = FakeResultsClient({
        (1, "2026-12-23"): {
            "9001": {"s": 5, "ht": {"c": 2}, "at": {"c": 1}},
            "9002": {"s": 6, "ht": {"c": None}, "at": {"c": 1}},
            "9003": {"s": "6", "ht": {"c": 1}, "at": {"c": 0}},
        }
    })
    rows = [_prediction("9001"), _prediction("9002"), _prediction("9003")]

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        rows, start_date="2026-12-23", end_date="2026-12-23", now=NOW
    )

    assert results == []
    assert stats["not_finished_events"] == 2
    assert stats["invalid_score_events"] == 1


def test_result_provider_quarantines_conflicting_prediction_identity_for_same_event():
    client = FakeResultsClient({
        (1, "2026-12-23"): {
            "9001": {"s": 6, "ht": {"c": 2}, "at": {"c": 1}}
        }
    })
    rows = [
        _prediction("9001"),
        _prediction("9001", home="Different Home FC"),
    ]

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        rows, start_date="2026-12-23", end_date="2026-12-23", now=NOW
    )

    assert results == []
    assert stats["ambiguous_event_ids"] == 1


def test_result_provider_does_not_infer_missing_cross_provider_identity():
    event = _prediction()
    event["provider_event"] = {}
    client = FakeResultsClient({})

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [event], start_date="2026-12-23", end_date="2026-12-23", now=NOW
    )

    assert results == []
    assert stats["unlinked_pending_predictions"] == 1
    assert client.calls == []


def test_verified_iddaa_event_link_is_persisted_and_can_settle_prediction():
    kickoff = NOW - timedelta(hours=2)
    recorded_at = kickoff - timedelta(hours=1)
    fixture = Fixture(
        "football", "Home FC", "Away FC", "Test League", kickoff,
        "SportScore", "sportscore-55",
        {"iddaa_com": {"event_id": "9001", "mbs": 1}},
    )
    probabilities = {
        "home_win": 0.55, "draw": 0.25, "away_win": 0.20,
        "btts_yes": 0.60, "btts_no": 0.40,
    }
    prediction = ModelPrediction(
        "football", fixture.identity, "model-v1", 90, 1.5, 1.0, probabilities
    )
    mc = SimulationResult("mc", 10, {"home_win": 0.55}, {}, 1)
    stress = SimulationResult("stress", 10, {"home_win": 0.52}, {}, 2)
    bootstrap = SimulationResult("bootstrap", 10, {"home_win": 0.54}, {}, 3)
    bundle = SimulationBundle("football", fixture.identity, mc, stress, bootstrap, 4)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        prediction_store = PredictionStore(root / "predictions.jsonl")
        settlement_store = SettlementStore(
            root / "predictions.jsonl", root / "settlements.jsonl"
        )
        saved = prediction_store.save(
            fixture, DataQuality(90, True), prediction, bundle,
            recorded_at=recorded_at,
        )
        assert saved["provider_event"]["iddaa_event_id"] == "9001"

        client = FakeResultsClient({
            (1, (kickoff.astimezone(timezone(timedelta(hours=3))).date()).isoformat()): {
                "9001": {"s": 6, "ht": {"c": 2}, "at": {"c": 1}}
            }
        })
        results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
            prediction_store.list_records(),
            start_date=(kickoff - timedelta(days=1)).date().isoformat(),
            end_date=(kickoff + timedelta(days=1)).date().isoformat(),
            now=NOW,
        )
        settled = settlement_store.reconcile(results, settled_at=NOW)

        assert len(results) == 1
        assert len(settled) == 1
        assert settled[0]["status"] == "SETTLED"
        assert settled[0]["result_source"] == "iddaa.com"
        assert settled[0]["identity_match_method"] == "strict_event_fallback"
        assert stats["accepted_finished_results"] == 1


def test_result_requests_are_scoped_to_each_sports_local_fixture_dates():
    football = _prediction(
        "football-1", kickoff="2026-12-22T18:00:00+00:00"
    )
    basketball = _prediction(
        "basket-1", sport="basketball",
        kickoff="2026-12-23T19:00:00+00:00",
    )
    client = FakeResultsClient({
        (1, "2026-12-22"): {
            "football-1": {"s": 6, "ht": {"c": 1}, "at": {"c": 0}}
        },
        (2, "2026-12-23"): {
            "basket-1": {"s": 6, "ht": {"c": 98}, "at": {"c": 95}}
        },
    })

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [football, basketball],
        start_date="2026-12-22", end_date="2026-12-23", now=NOW,
    )

    assert len(results) == 2
    assert set(client.calls) == {
        (1, datetime(2026, 12, 22).date()),
        (2, datetime(2026, 12, 23).date()),
    }
    assert stats["result_requests"] == 2


def test_result_provider_excludes_unlinked_records_outside_requested_window():
    in_window = _prediction("without-link")
    in_window["provider_event"] = {}
    old = _prediction("old-without-link", kickoff="2026-12-01T12:00:00+00:00")
    old["provider_event"] = {}
    client = FakeResultsClient({})

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [in_window, old],
        start_date="2026-12-23", end_date="2026-12-23", now=NOW,
    )

    assert results == []
    assert stats["unlinked_pending_predictions"] == 1
    assert stats["result_requests"] == 0
    assert client.calls == []


def test_result_provider_rejects_reversed_requested_date_window():
    with pytest.raises(DataValidationError):
        IddaaComResultsProvider(FakeResultsClient({})).fetch_for_predictions(
            [],
            start_date="2026-12-24",
            end_date="2026-12-23",
            now=NOW,
        )


def test_iddaa_results_only_requests_supported_recent_history():
    predictions = []
    for index in range(30):
        day = (NOW.date() - timedelta(days=index)).isoformat()
        predictions.append(_prediction(
            event_id=f"event-{index}",
            kickoff=f"{day}T17:00:00+00:00",
        ))
    client = FakeResultsClient({})
    provider = IddaaComResultsProvider(
        client,
        max_dates_per_sport=14,
        recent_dates_per_sport=7,
    )

    results, stats = provider.fetch_for_predictions(
        predictions,
        start_date=(NOW.date() - timedelta(days=89)).isoformat(),
        end_date=NOW.date().isoformat(),
        now=NOW,
    )

    expected_supported_days = {
        (1, NOW.date() - timedelta(days=index))
        for index in range(4)
    }
    assert results == []
    assert stats["status"] == "HISTORY_WINDOW_LIMITED"
    assert stats["result_requests"] == 4
    assert stats["result_date_candidates_by_sport"]["football"] == 4
    assert stats["result_dates_selected_by_sport"]["football"] == 4
    assert stats["result_dates_deferred_by_sport"]["football"] == 0
    assert set(client.calls) == expected_supported_days
    assert stats["linked_predictions_outside_provider_history"] == 26
    assert stats["linked_predictions_outside_provider_history_by_sport"] == {
        "football": 26
    }
    assert stats["result_dates_outside_provider_history_by_sport"] == {
        "football": 26
    }


def test_result_provider_reports_matching_ledger_link_when_inline_id_is_also_present():
    event = _prediction("9001")
    client = FakeResultsClient({
        (1, "2026-12-23"): {
            "9001": {"s": 6, "ht": {"c": 2}, "at": {"c": 1}},
        }
    })

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [event],
        start_date="2026-12-23",
        end_date="2026-12-23",
        now=NOW,
        event_id_links={event["prediction_id"]: "9001"},
    )

    assert len(results) == 1
    assert stats["eligible_linked_predictions"] == 1
    assert stats["append_only_ledger_links_available_for_pending_predictions"] == 1
    assert stats["append_only_ledger_links_redundant_with_inline_id"] == 1
    assert stats["append_only_ledger_inline_conflicts"] == 0
    assert stats["sidecar_linked_predictions"] == 0


def test_result_provider_rejects_append_only_ledger_conflict_with_inline_event_id():
    event = _prediction("9001")
    client = FakeResultsClient({
        (1, "2026-12-23"): {
            "9001": {"s": 6, "ht": {"c": 2}, "at": {"c": 1}},
            "9002": {"s": 6, "ht": {"c": 3}, "at": {"c": 0}},
        }
    })

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [event],
        start_date="2026-12-23",
        end_date="2026-12-23",
        now=NOW,
        event_id_links={event["prediction_id"]: "9002"},
    )

    assert results == []
    assert stats["eligible_linked_predictions"] == 0
    assert stats["append_only_ledger_links_available_for_pending_predictions"] == 1
    assert stats["append_only_ledger_links_redundant_with_inline_id"] == 0
    assert stats["append_only_ledger_inline_conflicts"] == 1
    assert client.calls == []


def test_result_provider_rejects_malformed_append_only_ledger_event_id():
    event = _prediction()
    event["provider_event"] = {}
    client = FakeResultsClient({})

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [event],
        start_date="2026-12-23",
        end_date="2026-12-23",
        now=NOW,
        event_id_links={event["prediction_id"]: "../9001"},
    )

    assert results == []
    assert stats["unlinked_pending_predictions"] == 1
    assert stats["append_only_ledger_invalid_ids"] == 1
    assert client.calls == []


def test_result_provider_uses_exact_persisted_event_link_without_mutating_prediction():
    event = _prediction("9001")
    event["provider_event"] = {}
    original_event_metadata = dict(event["provider_event"])
    client = FakeResultsClient({
        (1, "2026-12-23"): {
            "9001": {"s": 6, "ht": {"c": 2}, "at": {"c": 1}}
        }
    })

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [event],
        start_date="2026-12-23",
        end_date="2026-12-23",
        now=NOW,
        event_id_links={event["prediction_id"]: "9001"},
    )

    assert len(results) == 1
    assert results[0].fixture.provider_match_id == "9001"
    assert results[0].fixture.source_payload["iddaa_event_link_source"] == (
        "append_only_exact_identity_ledger"
    )
    assert stats["sidecar_linked_predictions"] == 1
    assert event["provider_event"] == original_event_metadata


def test_result_provider_skips_dates_outside_history_without_losing_recent_results():
    older = _prediction(
        "9001", kickoff="2026-12-27T17:00:00+00:00"
    )
    recent = _prediction(
        "9002", kickoff="2026-12-28T17:00:00+00:00"
    )
    client = FakeResultsClient({
        (1, "2026-12-28"): {
            "9002": {"s": 6, "ht": {"c": 2}, "at": {"c": 1}}
        }
    })
    local_now = datetime(
        2026, 12, 31, 20, 0, tzinfo=timezone(timedelta(hours=3))
    )

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [older, recent],
        start_date="2026-12-27",
        end_date="2026-12-31",
        now=local_now,
    )

    assert len(results) == 1
    assert results[0].fixture.provider_match_id == "9002"
    assert client.calls == [(1, datetime(2026, 12, 28).date())]
    assert stats["linked_predictions_outside_provider_history"] == 1
    assert stats["linked_predictions_outside_provider_history_by_sport"] == {
        "football": 1
    }
    assert stats["result_dates_outside_provider_history_by_sport"] == {
        "football": 1
    }
    assert stats["status"] == "PARTIAL_HISTORY_WINDOW"


def test_result_provider_reports_history_limit_when_all_linked_dates_are_too_old():
    old_prediction = _prediction(
        "9001", kickoff="2026-12-27T17:00:00+00:00"
    )
    client = FakeResultsClient({})
    local_now = datetime(
        2026, 12, 31, 20, 0, tzinfo=timezone(timedelta(hours=3))
    )

    results, stats = IddaaComResultsProvider(client).fetch_for_predictions(
        [old_prediction],
        start_date="2026-12-27",
        end_date="2026-12-31",
        now=local_now,
    )

    assert results == []
    assert client.calls == []
    assert stats["eligible_linked_predictions"] == 0
    assert stats["linked_predictions_outside_provider_history"] == 1
    assert stats["status"] == "HISTORY_WINDOW_LIMITED"
