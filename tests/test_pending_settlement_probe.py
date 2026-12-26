from datetime import datetime, timedelta, timezone
from scripts.probe_pending_settlements import probe_pending_results, reconcile_pending_results_from_feed

NOW = datetime(2026, 12, 21, 18, 0, tzinfo=timezone.utc)

def make_prediction(provider_id="ss-1"):
    return {"prediction_id": "prediction-123456789", "sport": "football",
            "provider": "SportScore", "provider_match_id": provider_id,
            "fixture_identity": f"sportscore:football:{provider_id}",
            "home_name": "Home", "away_name": "Away", "competition": "League",
            "kickoff": (NOW - timedelta(hours=2)).isoformat(),
            "provider_event": {"lookup_slug": "home-away-league"}}

def detail(status="finished", home="Home", provider_id="ss-1"):
    return {"match": {"id": provider_id, "home": home, "away": "Away",
            "competition": "League", "time": (NOW - timedelta(hours=2)).isoformat(),
            "status": status, "status_text": "FT" if status == "finished" else "Upcoming",
            "home_score": 2, "away_score": 1}}

class FakeClient:
    def __init__(self, payloads):
        self.payloads, self.calls = payloads, []
    def get_match_details(self, *, sport, match_id=None, slug=None, max_retries=None, timeout=None):
        self.calls.append((sport, match_id, slug))
        return self.payloads[(sport, match_id, slug)]

def test_probe_only_accepts_exact_finished_result():
    row = make_prediction()
    client = FakeClient({("football", None, "home-away-league"): detail(),
                         ("football", "ss-1", None): detail()})
    report = probe_pending_results([row], [], client, now=NOW)
    assert report["verified_finished"] == 1
    assert report["verified_samples"][0]["score"] == {"home": 2, "away": 1}
    assert report["read_only"] is True

def test_probe_does_not_accept_upcoming_detail():
    row = make_prediction()
    client = FakeClient({("football", None, "home-away-league"): detail("upcoming"),
                         ("football", "ss-1", None): detail("upcoming")})
    report = probe_pending_results([row], [], client, now=NOW)
    assert report["verified_finished"] == 0
    assert report["by_sport"]["football"]["not_finished_or_invalid"] == 1
    assert report["unresolved_samples"][0]["provider_status_text"] == "Upcoming"
    assert report["unresolved_samples"][0]["provider_scores"] == {"home": 2, "away": 1}

def test_probe_rejects_wrong_event_identity_even_when_not_finished():
    row = make_prediction()
    client = FakeClient({
        ("football", None, "home-away-league"): detail(
            "upcoming", home="Wrong", provider_id="different-id"
        ),
        ("football", "ss-1", None): detail(
            "upcoming", home="Wrong", provider_id="different-id"
        ),
    })
    report = probe_pending_results([row], [], client, now=NOW)
    assert report["verified_finished"] == 0
    assert report["by_sport"]["football"]["identity_mismatch"] == 1


def test_probe_rejects_wrong_event_identity():
    row = make_prediction()
    client = FakeClient({("football", None, "home-away-league"): detail(home="Wrong", provider_id="different-id"),
                         ("football", "ss-1", None): detail(home="Wrong", provider_id="different-id")})
    report = probe_pending_results([row], [], client, now=NOW)
    assert report["verified_finished"] == 0
    assert report["by_sport"]["football"]["identity_mismatch"] == 1

def test_probe_skips_settled_and_future_predictions():
    row = make_prediction()
    future = make_prediction("future-id")
    future["kickoff"] = (NOW + timedelta(hours=1)).isoformat()
    client = FakeClient({})
    report = probe_pending_results([row, future],
        [{"prediction_id": row["prediction_id"]}], client, now=NOW)
    assert report["pending_checked"] == 0
    assert client.calls == []

def test_probe_defers_excess_pending_lookups_without_losing_audit_rows():
    rows = []
    payloads = {}
    for index in range(35):
        row = make_prediction(f"ss-{index}")
        row["prediction_id"] = f"prediction-{index}"
        row["provider_event"] = {}
        rows.append(row)
        payloads[("football", f"ss-{index}", None)] = detail(
            "upcoming", provider_id=f"ss-{index}"
        )
    client = FakeClient(payloads)
    report = probe_pending_results(rows, [], client, now=NOW, max_detail_lookups=10)
    assert report["pending_checked"] == 35
    assert report["detail_lookup_budget"] == 10
    assert report["deferred_by_lookup_budget"] == 25
    assert len(client.calls) <= 10
    assert sum(row["status"] == "DEFERRED_LOOKUP_BUDGET" for row in report["unresolved_samples"]) == 25


def test_apply_mode_appends_only_verified_result():
    row = make_prediction()
    client = FakeClient({
        ("football", None, "home-away-league"): detail(),
        ("football", "ss-1", None): detail(),
    })
    class FakeSettlementStore:
        def __init__(self):
            self.saved = []
        def settle(self, result, *, settled_at):
            self.saved.append((result.home_score, result.away_score, settled_at))
            return [{"status": "SETTLED"}]
    store = FakeSettlementStore()
    report = probe_pending_results(
        [row], [], client, now=NOW, settlement_store=store, apply=True
    )
    assert report["read_only"] is False
    assert report["apply_mode"] is True
    assert report["settled_count"] == 1
    assert store.saved[0][:2] == (2, 1)


def test_apply_reconciliation_uses_bulk_finished_feed_before_detail_fallback():
    row = make_prediction()
    class FakeBulkSettlementStore:
        def __init__(self):
            self.called = None
            self.last_reconciliation_errors = []
            self.last_reconciliation_stats = {
                "accepted_finished_results": 1,
                "by_sport": {
                    "football": {
                        "pending_past_kickoff_predictions": 1,
                        "accepted_finished_feed_results": 1,
                        "accepted_finished_detail_results": 0,
                        "pending_prediction_samples": [],
                    },
                    "basketball": {"pending_past_kickoff_predictions": 0},
                },
            }
        def list_records(self):
            return []
        def reconcile_provider(self, client, start_date, end_date, *, settled_at):
            self.called = (start_date, end_date, settled_at)
            return [{"status": "SETTLED"}]
    store = FakeBulkSettlementStore()
    report = reconcile_pending_results_from_feed(
        [row], store, object(), now=NOW
    )
    assert store.called[0] == (NOW - timedelta(hours=2)).date().isoformat()
    assert store.called[1] == NOW.date().isoformat()
    assert report["settled_count"] == 1
    assert report["verified_finished"] == 1
    assert report["read_only"] is False


def test_probe_keeps_all_unresolved_samples_for_audit():
    rows = []
    payloads = {}
    for index in range(25):
        provider_id = f"ss-{index}"
        row = make_prediction(provider_id)
        row["prediction_id"] = f"prediction-{index}"
        row["provider_event"] = {}
        rows.append(row)
        payloads[("football", provider_id, None)] = detail(
            "upcoming", provider_id=provider_id
        )
    client = FakeClient(payloads)

    report = probe_pending_results(rows, [], client, now=NOW, max_detail_lookups=25)

    assert report["pending_checked"] == 25
    assert report["verified_finished"] == 0
    assert len(report["unresolved_samples"]) == 25
    assert report["by_sport"]["football"]["provider_status_counts"] == {"upcoming": 25}
    assert report["by_sport"]["football"]["provider_status_text_counts"] == {"Upcoming": 25}



def test_apply_reconciliation_uses_official_iddaa_results_for_linked_pending_predictions():
    row = make_prediction("9001")
    row["provider_event"] = {"lookup_slug": "home-away-league"}

    class FakeBulkSettlementStore:
        def __init__(self):
            self.last_reconciliation_errors = []
            self.last_reconciliation_stats = {
                "accepted_finished_results": 0,
                "by_sport": {
                    "football": {
                        "pending_past_kickoff_predictions": 1,
                        "accepted_finished_results": 0,
                        "unsettled_past_predictions": 1,
                        "pending_prediction_samples": [],
                    },
                    "basketball": {
                        "pending_past_kickoff_predictions": 0,
                        "unsettled_past_predictions": 0,
                    },
                },
            }
            self.iddaa_reconciled = []

        def list_records(self):
            return []

        def reconcile_provider(self, client, start_date, end_date, *, settled_at):
            return []

        def reconcile(self, results, *, settled_at):
            self.iddaa_reconciled.extend(results)
            return [{"status": "SETTLED", "prediction_id": row["prediction_id"]}]

    class FakeIddaaResultsClient:
        def __init__(self):
            self.calls = []

        def get_live_results(self, sport_id, day):
            self.calls.append((sport_id, day.isoformat()))
            return {
                "9001": {
                    "s": 6,
                    "ht": {"c": 2},
                    "at": {"c": 1},
                }
            }

    store = FakeBulkSettlementStore()
    iddaa_client = FakeIddaaResultsClient()
    report = reconcile_pending_results_from_feed(
        [row], store, object(), now=NOW,
        iddaa_results_client=iddaa_client,
        event_id_links={row["prediction_id"]: "9001"},
    )

    assert len(store.iddaa_reconciled) == 1
    assert store.iddaa_reconciled[0].fixture.provider == "iddaa.com"
    assert store.iddaa_reconciled[0].fixture.provider_match_id == "9001"
    assert (store.iddaa_reconciled[0].home_score, store.iddaa_reconciled[0].away_score) == (2, 1)
    assert report["settled_count"] == 1
    assert report["verified_finished"] == 1
    assert report["secondary_providers"]["iddaa.com"]["accepted_finished_results"] == 1
    assert report["secondary_providers"]["iddaa.com"]["settled_predictions"] == 1
    assert report["secondary_providers"]["iddaa.com"]["sidecar_linked_predictions"] == 1
    assert iddaa_client.calls


def test_iddaa_partial_result_feed_failure_is_reported_as_warning():
    row = make_prediction("9001")
    row["provider_event"] = {"iddaa_event_id": "9001"}

    class FakeSettlementStore:
        def __init__(self):
            self.last_reconciliation_errors = []
            self.last_reconciliation_stats = {
                "accepted_finished_results": 0,
                "by_sport": {
                    "football": {
                        "pending_past_kickoff_predictions": 1,
                        "unsettled_past_predictions": 1,
                        "pending_prediction_samples": [],
                    },
                    "basketball": {
                        "pending_past_kickoff_predictions": 0,
                        "unsettled_past_predictions": 0,
                    },
                },
            }

        def list_records(self):
            return []

        def reconcile_provider(self, client, start_date, end_date, *, settled_at):
            return []

        def reconcile(self, results, *, settled_at):
            return []

    class FailingIddaaResultsClient:
        def get_live_results(self, sport_id, day):
            raise RuntimeError("temporary official result feed outage")

    report = reconcile_pending_results_from_feed(
        [row], FakeSettlementStore(), object(), now=NOW,
        iddaa_results_client=FailingIddaaResultsClient(),
    )

    assert report["status"] == "SUCCEEDED_WITH_WARNINGS"
    provider = report["secondary_providers"]["iddaa.com"]
    assert provider["status"] == "FAILED"
    assert provider["result_request_errors"]
    assert any("iddaa.com sonuç sorgusu" in error for error in report["errors"])
