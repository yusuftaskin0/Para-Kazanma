from datetime import datetime, timedelta, timezone

from scripts.engine.data.odds import IddaaOddsSnapshot
from scripts.engine.storage.iddaa_event_links import IddaaEventLinkStore


NOW = datetime(2026, 12, 26, 16, 0, tzinfo=timezone.utc)


def prediction(*, prediction_id="prediction-1", provider_id="sportscore-1", home="Home FC"):
    return {
        "prediction_id": prediction_id,
        "fixture_identity": f"football:SportScore:{provider_id}",
        "sport": "football",
        "provider": "SportScore",
        "provider_match_id": provider_id,
        "home_name": home,
        "away_name": "Away FC",
        "competition": "Test League",
        "kickoff": (NOW + timedelta(hours=2)).isoformat(),
        "provider_event": {},
    }


def snapshot(*, provider_id="sportscore-1", event_id="9001"):
    key = ("football", "sportscore", provider_id)
    return IddaaOddsSnapshot(
        bookmaker="iddaa.com",
        captured_at=NOW,
        fixtures={key: {"home_win": 1.8}},
        source="iddaa.com:sportsbookv2",
        parity_verified=True,
        fixture_mbs={key: 1},
        fixture_iddaa_event_ids={key: event_id},
    )


def test_append_only_event_links_are_exactly_bound_to_prediction_fixture_identity(tmp_path):
    rows = [
        prediction(),
        prediction(prediction_id="prediction-other", provider_id="other-match"),
    ]
    store = IddaaEventLinkStore(tmp_path / "iddaa_event_links.jsonl")

    stats = store.append_for_predictions(rows, snapshot(), linked_at=NOW)

    assert stats["exact_links_appended"] == 1
    assert stats["conflicts_quarantined"] == 0
    assert store.mapping_for(rows) == {"prediction-1": "9001"}
    assert rows[0]["provider_event"] == {}


def test_event_link_ledger_is_idempotent_and_never_overwrites_conflicting_links(tmp_path):
    row = prediction()
    store = IddaaEventLinkStore(tmp_path / "iddaa_event_links.jsonl")

    first = store.append_for_predictions([row], snapshot(event_id="9001"), linked_at=NOW)
    second = store.append_for_predictions([row], snapshot(event_id="9001"), linked_at=NOW)
    conflict = store.append_for_predictions([row], snapshot(event_id="9002"), linked_at=NOW)

    assert first["exact_links_appended"] == 1
    assert second["already_linked"] == 1
    assert conflict["conflicts_quarantined"] == 1
    assert store.mapping_for([row]) == {"prediction-1": "9001"}
    assert len(store.list_records()) == 1


def test_event_link_mapping_revalidates_full_identity_and_quarantines_corruption(tmp_path):
    row = prediction()
    store = IddaaEventLinkStore(tmp_path / "iddaa_event_links.jsonl")
    store.append_for_predictions([row], snapshot(), linked_at=NOW)

    changed = dict(row, home_name="A different home team")
    assert store.mapping_for([changed]) == {}

    record = store.list_records()[0]
    record["iddaa_event_id"] = "9002"
    with store.path.open("a", encoding="utf-8") as handle:
        import json
        handle.write(json.dumps(record) + "\\n")
    assert store.mapping_for([row]) == {}


def test_event_link_ledger_rejects_malformed_event_ids(tmp_path):
    row = prediction()
    store = IddaaEventLinkStore(tmp_path / "iddaa_event_links.jsonl")

    stats = store.append_for_predictions(
        [row], snapshot(event_id="../9001"), linked_at=NOW
    )

    assert stats["exact_links_appended"] == 0
    assert store.mapping_for([row]) == {}
