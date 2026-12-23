from datetime import datetime, timedelta, timezone

from scripts.probe_iddaa_com_contract import inspect_contract


def _event(event_id, mbs, kickoff):
    return {
        "i": event_id,
        "d": kickoff.timestamp(),
        "ci": 10,
        "hn": "Home",
        "an": "Away",
        "mbc": mbs,
        "m": [],
    }


def test_contract_probe_reports_mbs_distribution_per_event_type():
    now = datetime(2026, 12, 24, 10, tzinfo=timezone.utc)
    kickoff = now + timedelta(hours=2)
    result = inspect_contract(
        {
            "1:type=0": {"data": {"events": [_event(1, 1, kickoff), _event(2, 2, kickoff)]}},
            "1:type=1": {"data": {"events": [_event(3, 1, kickoff)]}},
            "2:type=0": {"data": {"events": [_event(4, 3, kickoff)]}},
        },
        {"data": [{"i": 10, "n": "League", "si": "1"}]},
        {"data": {"m": {}}},
        now=now,
    )

    assert result["status"] == "CONTRACT_OK"
    assert result["by_sport_query"]["1:type=0"]["upcoming_events_mbs_one"] == 1
    assert result["by_sport_query"]["1:type=0"]["mbs_value_counts"] == {
        "int:1": 1, "int:2": 1,
    }
    assert result["by_sport_query"]["1:type=1"]["upcoming_events_mbs_one"] == 1
    assert result["by_sport_query"]["2:type=0"]["mbs_value_counts"] == {
        "int:3": 1,
    }


def test_contract_probe_records_invalid_event_type_queries_without_failing_default_feeds():
    now = datetime(2026, 12, 24, 10, tzinfo=timezone.utc)
    kickoff = now + timedelta(hours=2)
    result = inspect_contract(
        {
            "1:type=0": {"data": {"events": [_event(1, 1, kickoff)]}},
            "2:type=0": {"data": {"events": [_event(2, 1, kickoff)]}},
            "1:type=4": {"probe_error": "HTTP 400"},
        },
        {"data": []},
        {"data": {"m": {}}},
        now=now,
    )

    assert result["status"] == "CONTRACT_PARTIAL"
    assert result["query_errors"] == [{"query": "1:type=4", "error": "HTTP 400"}]
    assert result["by_sport_query"]["1:type=4"]["status"] == "QUERY_FAILED"


def test_contract_probe_fails_when_a_default_sport_feed_fails():
    now = datetime(2026, 12, 24, 10, tzinfo=timezone.utc)
    kickoff = now + timedelta(hours=2)
    result = inspect_contract(
        {
            "1:type=0": {"data": {"events": [_event(1, 1, kickoff)]}},
            "2:type=0": {"probe_error": "HTTP 503"},
            "1:type=1": {"data": {"events": []}},
        },
        {"data": []},
        {"data": {"m": {}}},
        now=now,
    )

    assert result["status"] == "CONTRACT_FAILED"
    assert result["required_query_failures"] == ["2:type=0"]
