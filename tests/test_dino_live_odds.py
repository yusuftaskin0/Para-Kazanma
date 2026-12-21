from datetime import datetime, timedelta, timezone

import pytest

from scripts.engine.errors import DataSourceError
from scripts.probe_dino_live_odds import exit_code_for_result, inspect_live_odds_payload


UTC = timezone.utc
NOW = datetime(2026, 12, 21, 12, 0, tzinfo=UTC)


def payload(*, as_of=None, updated_at=None):
    return {
        "as_of": (as_of or NOW).isoformat(),
        "events": [{
            "books": [{
                "key": "iddaa_tr",
                "markets": [{
                    "period": "game",
                    "main": True,
                    "paused": False,
                    "updated_at": (updated_at or NOW - timedelta(minutes=2)).isoformat(),
                    "outcomes": [
                        {"side": "home", "price": "1.85"},
                        {"side": "away", "price": "2.10"},
                    ],
                }],
            }],
        }],
    }


def test_live_probe_accepts_fresh_iddaa_tr_price_market():
    result = inspect_live_odds_payload(payload(), received_at=NOW)
    assert result["status"] == "PRICED_EVENT"
    assert result["iddaa_priced_events"] == 1
    assert result["usable_markets"] == 1


def test_live_probe_rejects_stale_response_as_of():
    stale = NOW - timedelta(minutes=16)
    with pytest.raises(DataSourceError, match="as_of güncel değil"):
        inspect_live_odds_payload(
            payload(as_of=stale, updated_at=stale),
            received_at=NOW,
        )


def test_live_probe_does_not_treat_other_book_as_iddaa():
    data = payload()
    data["events"][0]["books"][0]["key"] = "other_book"
    result = inspect_live_odds_payload(data, received_at=NOW)
    assert result["status"] == "NO_USABLE_PRICED_EVENT"
    assert result["iddaa_priced_events"] == 0


def test_no_upcoming_event_is_neutral_for_smoke_exit_code():
    data = payload()
    data["events"] = []
    result = inspect_live_odds_payload(data, received_at=NOW)
    assert result["status"] == "NO_USABLE_PRICED_EVENT"
    assert exit_code_for_result(result) == 0


def test_returned_event_without_iddaa_price_is_still_a_failed_probe():
    data = payload()
    data["events"][0]["books"][0]["key"] = "other_book"
    result = inspect_live_odds_payload(data, received_at=NOW)
    assert exit_code_for_result(result) == 2


def test_live_probe_rejects_naive_response_timestamp():
    data = payload()
    data["as_of"] = "2026-12-21T12:00:00"
    with pytest.raises(DataSourceError, match="saat dilimi"):
        inspect_live_odds_payload(data, received_at=NOW)
