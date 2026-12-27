from datetime import datetime, timedelta, timezone

from scripts.probe_iddaa_com_contract import (
    _fetch_type_one_details,
    _summarize_type_one_details,
    _type_one_detail_candidates,
    inspect_contract,
)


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



def test_type_one_detail_probe_counts_only_exact_id_mbs1_priced_details():
    now = datetime(2026, 12, 27, 10, tzinfo=timezone.utc)
    kickoff = now + timedelta(hours=3)
    events = {
        "1:type=1": {
            "data": {
                "events": [
                    _event(101, 1, kickoff),
                    _event(102, 2, kickoff),
                ]
            }
        }
    }
    details = {
        "1:101": {
            "data": {
                "i": 101,
                "hn": "Home",
                "an": "Away",
                "ci": 10,
                "d": kickoff.timestamp(),
                "mbc": 1,
                "m": [{"t": 1, "st": 1, "o": [{"n": "1", "odd": 1.8}, {"n": "2", "odd": 2.1}]}],
            }
        }
    }

    selected = _type_one_detail_candidates(events, now=now, per_sport=5)
    summary = _summarize_type_one_details(events, details)

    assert selected == [("1", "101")]
    assert summary["diagnostic_only"] is True
    assert summary["requested"] == 1
    assert summary["identity_verified"] == 1
    assert summary["event_identity_verified"] == 1
    assert summary["mbs_verified"] == 1
    assert summary["with_markets"] == 1
    assert summary["with_valid_prices"] == 1
    assert summary["usable_detail_samples"] == 1
    assert summary["samples"][0]["outcome"] == "EXACT_ID_MBS1_FIXTURE_FIELDS_PRICED_DETAIL"


def test_type_one_detail_probe_rejects_mismatched_event_id_and_unverified_mbs():
    now = datetime(2026, 12, 27, 10, tzinfo=timezone.utc)
    kickoff = now + timedelta(hours=3)
    events = {
        "1:type=1": {"data": {"events": [_event(101, 1, kickoff)]}}
    }
    details = {
        "1:101": {
            "data": {
                "i": 999,
                "hn": "Home",
                "an": "Away",
                "ci": 10,
                "d": kickoff.timestamp(),
                "mbc": 2,
                "m": [{"t": 1, "st": 1, "o": [{"n": "1", "odd": 1.8}]}],
            }
        }
    }

    summary = _summarize_type_one_details(events, details)

    assert summary["identity_verified"] == 0
    assert summary["event_identity_verified"] == 1
    assert summary["mbs_verified"] == 0
    assert summary["with_valid_prices"] == 1
    assert summary["usable_detail_samples"] == 0
    assert summary["samples"][0]["outcome"] == "DETAIL_IDENTITY_OR_MBS_NOT_VERIFIED"


def test_type_one_detail_candidate_selection_excludes_unsupported_mbs_and_past_events():
    now = datetime(2026, 12, 27, 10, tzinfo=timezone.utc)
    events = {
        "1:type=1": {
            "data": {
                "events": [
                    _event(1, 1, now - timedelta(minutes=1)),
                    _event(2, 2, now + timedelta(hours=1)),
                    _event(3, 1, now + timedelta(hours=2)),
                ]
            }
        },
        "2:type=1": {
            "data": {
                "events": [
                    _event(4, 1, now + timedelta(hours=3)),
                ]
            }
        },
    }

    assert _type_one_detail_candidates(events, now=now, per_sport=1) == [
        ("1", "3"),
        ("2", "4"),
    ]



def test_type_one_detail_fetch_reuses_open_http_session(monkeypatch):
    now = datetime(2026, 12, 27, 10, tzinfo=timezone.utc)
    kickoff = now + timedelta(hours=3)
    events = {
        "1:type=1": {
            "data": {"events": [_event(101, 1, kickoff)]}
        }
    }

    class FakeSession:
        closed = False

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            self.closed = True

    calls = []

    def fake_get(session, path, params=None):
        assert session.closed is False
        calls.append(path)
        return {
            "data": {
                "i": 101,
                "hn": "Home",
                "an": "Away",
                "ci": 10,
                "d": kickoff.timestamp(),
                "mbc": 1,
                "m": [],
            }
        }

    session = FakeSession()
    monkeypatch.setattr("scripts.probe_iddaa_com_contract._get", fake_get)
    with session:
        details = _fetch_type_one_details(session, events, now=now)

    assert calls == ["event/101"]
    assert session.closed is True
    assert details["1:101"]["data"]["i"] == 101
