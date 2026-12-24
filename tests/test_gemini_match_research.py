from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from scripts.engine.integrations.research import (
    GeminiSearchResearcher,
    _fixture_ref,
)
from scripts.engine.schemas import Fixture
from scripts.engine.integrations.reporting import build_daily_report


NOW = datetime(2026, 12, 23, 20, 0, tzinfo=timezone.utc)
SUGGESTIONS = '<div class="search-suggestion"><a href="https://www.google.com/search?q=match">Search</a></div>'


def fixture(
    home="Home FC",
    away="Away FC",
    *,
    provider="SportScore",
    provider_id="match-1",
    sport="football",
):
    return Fixture(
        sport=sport,
        home_name=home,
        away_name=away,
        competition="Test League",
        kickoff=NOW + timedelta(hours=2),
        provider=provider,
        provider_match_id=provider_id,
        source_payload={},
    )


def grounded_response(ref_one, ref_two=None):
    lines = [
        f"MATCH_REF:{ref_one}",
        "Latest result: Home FC won 2-0 on 2026-12-20.",
    ]
    if ref_two:
        lines += [
            f"MATCH_REF:{ref_two}",
            "NO_VERIFIED_WEB_EVIDENCE.",
        ]
    answer = "\n".join(lines)
    segment_text = "Latest result: Home FC won 2-0 on 2026-12-20."
    start = answer.index(segment_text)
    data = {
        "candidates": [{
            "content": {"parts": [{"text": answer}]},
            "groundingMetadata": {
                "webSearchQueries": ["Home FC latest match result 2026-12-20"],
                "groundingChunks": [{
                    "web": {"uri": "https://sports.example/match", "title": "Sports Example"}
                }],
                "groundingSupports": [{
                    "segment": {
                        "startIndex": start,
                        "endIndex": start + len(segment_text),
                        "text": segment_text,
                    },
                    "groundingChunkIndices": [0],
                }],
                "searchEntryPoint": {"renderedContent": SUGGESTIONS},
            },
        }]
    }
    return data, answer, segment_text


class FakeResponse:
    def __init__(self, payload, status=200):
        self.status_code = status
        self._payload = payload
        self.headers = {}
        self.closed = False

    def json(self):
        return self._payload

    def close(self):
        self.closed = True


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def post(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        response = self.responses.pop(0)
        return response

    def close(self):
        pass


def test_gemini_research_uses_google_search_grounding_and_api_key_header():
    item = fixture()
    ref = _fixture_ref(item)
    payload, _, _ = grounded_response(ref)
    session = FakeSession([FakeResponse(payload)])
    researcher = GeminiSearchResearcher(
        "test-secret",
        session=session,
        batch_size=1,
        max_requests=1,
        pause_seconds=0,
    )

    response, error = researcher._request("research this fixture")

    assert error is None
    assert response == payload
    args, kwargs = session.calls[0]
    assert args[0].endswith("/models/gemini-3.5-flash-lite:generateContent")
    assert kwargs["headers"]["x-goog-api-key"] == "test-secret"
    assert kwargs["json"]["tools"] == [{"googleSearch": {}}]
    assert kwargs["timeout"] == 12


def test_batch_parser_keeps_only_text_with_fixture_level_source_citations():
    first, second = fixture(), fixture("Away FC", "Home FC", provider_id="match-2")
    first_ref, second_ref = _fixture_ref(first), _fixture_ref(second)
    payload, _, segment_text = grounded_response(first_ref, second_ref)

    records, stats = GeminiSearchResearcher._parse_batch(
        payload,
        [(first_ref, first), (second_ref, second)],
        researched_at=NOW,
        batch_id="batch-1",
    )

    assert [row["fixture_ref"] for row in records] == [first_ref, second_ref]
    assert records[0]["status"] == "SUCCEEDED"
    assert records[0]["summary"] == segment_text
    assert records[0]["sources"] == [{
        "url": "https://sports.example/match", "title": "Sports Example"
    }]
    assert records[1]["status"] == "NO_VERIFIED_WEB_SOURCE"
    assert records[1]["summary"] == ""
    assert records[1]["sources"] == []
    assert stats["search_queries"] == 1
    assert stats["fixtures_with_citations"] == 1


def test_research_writes_json_and_html_with_exact_google_suggestion_markup(tmp_path):
    item = fixture()
    ref = _fixture_ref(item)
    payload, _, _ = grounded_response(ref)
    session = FakeSession([FakeResponse(payload)])
    researcher = GeminiSearchResearcher(
        "test-secret", session=session, batch_size=1, max_requests=1, pause_seconds=0
    )

    stats = researcher.research_fixtures(
        [item],
        now=NOW,
        store_path=tmp_path / "data" / "match_research.jsonl",
        reports_dir=tmp_path / "reports",
    )

    json_report = json.loads(
        (tmp_path / "reports" / "v8_match_research_latest.json").read_text("utf-8")
    )
    html_report = (tmp_path / "reports" / "v8_match_research_latest.html").read_text("utf-8")

    assert stats["status"] == "SUCCEEDED"
    assert stats["fixtures_total"] == 1
    assert stats["fixtures_with_cited_sources"] == 1
    assert stats["search_queries_count"] == 1
    assert json_report["fixtures"][0]["fixture_ref"] == ref
    assert SUGGESTIONS in html_report
    assert "Home FC latest match result" in html_report
    assert "Sports Example" in html_report
    assert html_report.index("Latest result:") < html_report.index(SUGGESTIONS)
    assert len((tmp_path / "data" / "match_research.jsonl").read_text("utf-8").splitlines()) == 1


def test_fresh_successful_research_cache_prevents_duplicate_paid_requests(tmp_path):
    item = fixture()
    ref = _fixture_ref(item)
    cached = {
        "fixture_ref": ref,
        "sport": "football",
        "home": "Home FC",
        "away": "Away FC",
        "competition": "Test League",
        "kickoff_utc": item.kickoff.isoformat(),
        "provider": "SportScore",
        "provider_match_id": "match-1",
        "status": "SUCCEEDED",
        "researched_at": NOW.isoformat(),
        "batch_id": "previous-batch",
        "summary": "Cached cited fact.",
        "sources": [{"url": "https://sports.example/cached", "title": "Cached source"}],
        "citation_segments": [{
            "start": 0, "end": 18, "text": "Cached cited fact.",
            "sources": [{"url": "https://sports.example/cached", "title": "Cached source"}],
        }],
        "search_queries": ["Cached search query"],
        "search_suggestions_html": SUGGESTIONS,
    }
    store = tmp_path / "data" / "match_research.jsonl"
    store.parent.mkdir(parents=True)
    store.write_text(json.dumps(cached) + "\n", encoding="utf-8")
    session = FakeSession([])
    researcher = GeminiSearchResearcher("test-secret", session=session)

    stats = researcher.research_fixtures(
        [item],
        now=NOW + timedelta(hours=1),
        store_path=store,
        reports_dir=tmp_path / "reports",
    )

    assert stats["fixtures_cached_fresh"] == 1
    assert stats["fixtures_submitted_to_search"] == 0
    assert stats["requests_attempted"] == 0
    assert session.calls == []
    report = (tmp_path / "reports" / "v8_match_research_latest.html").read_text("utf-8")
    assert SUGGESTIONS in report


def test_cache_expires_after_configured_ttl_and_refreshes(tmp_path):
    item = fixture()
    ref = _fixture_ref(item)
    payload, _, _ = grounded_response(ref)
    stale = {
        "fixture_ref": ref,
        "status": "SUCCEEDED",
        "researched_at": (NOW - timedelta(hours=7)).isoformat(),
        "sources": [{"url": "https://sports.example", "title": "Old"}],
        "summary": "old",
    }
    store = tmp_path / "data" / "match_research.jsonl"
    store.parent.mkdir(parents=True)
    store.write_text(json.dumps(stale) + "\n", encoding="utf-8")
    researcher = GeminiSearchResearcher(
        "test-secret",
        session=FakeSession([FakeResponse(payload)]),
        batch_size=1,
        max_requests=1,
        pause_seconds=0,
    )

    stats = researcher.research_fixtures(
        [item],
        now=NOW,
        store_path=store,
        reports_dir=tmp_path / "reports",
    )

    assert stats["fixtures_cached_fresh"] == 0
    assert stats["fixtures_submitted_to_search"] == 1
    assert stats["fixtures_with_cited_sources"] == 1


def test_missing_api_key_skips_external_requests_but_still_writes_diagnostics(tmp_path):
    item = fixture()
    session = FakeSession([])
    researcher = GeminiSearchResearcher(None, session=session)

    stats = researcher.research_fixtures(
        [item],
        now=NOW,
        store_path=tmp_path / "data" / "research.jsonl",
        reports_dir=tmp_path / "reports",
    )

    assert stats["status"] == "SKIPPED_MISSING_API_KEY"
    assert stats["fixtures_not_processed"] == 1
    assert stats["requests_attempted"] == 0
    assert session.calls == []
    assert (tmp_path / "reports" / "v8_match_research_latest.html").exists()


def test_request_budget_is_enforced_and_unprocessed_fixtures_are_reported(tmp_path):
    fixtures = [
        fixture(home=f"Home FC {index}", provider_id=f"m-{index}")
        for index in range(3)
    ]
    ref = _fixture_ref(fixtures[0])
    payload, _, _ = grounded_response(ref)
    session = FakeSession([FakeResponse(payload)])
    researcher = GeminiSearchResearcher(
        "test-secret", session=session, batch_size=1, max_requests=1, pause_seconds=0
    )

    stats = researcher.research_fixtures(
        fixtures,
        now=NOW,
        store_path=tmp_path / "data" / "research.jsonl",
        reports_dir=tmp_path / "reports",
    )

    assert stats["requests_attempted"] == 1
    assert stats["fixtures_submitted_to_search"] == 1
    assert stats["fixtures_not_processed"] == 2
    assert len(session.calls) == 1


def test_research_api_auth_or_quota_failure_opens_circuit_breaker(tmp_path):
    item = fixture()
    session = FakeSession([FakeResponse({"error": "rate limited"}, status=429)])
    researcher = GeminiSearchResearcher(
        "test-secret",
        session=session,
        batch_size=1,
        max_requests=10,
        pause_seconds=0,
        max_retries=0,
    )

    stats = researcher.research_fixtures(
        [item],
        now=NOW,
        store_path=tmp_path / "data" / "research.jsonl",
        reports_dir=tmp_path / "reports",
    )

    assert stats["status"] == "FAILED"
    assert stats["provider_circuit_open"] is True
    assert stats["provider_error_codes"] == {"HTTP_429": 1}
    assert len(session.calls) == 1


def test_unreferenced_or_unsafe_source_urls_are_ignored():
    item = fixture()
    ref = _fixture_ref(item)
    payload, _, _ = grounded_response(ref)
    payload["candidates"][0]["groundingMetadata"]["groundingChunks"] = [
        {"web": {"uri": "javascript:alert(1)", "title": "Bad source"}}
    ]

    records, stats = GeminiSearchResearcher._parse_batch(
        payload, [(ref, item)], researched_at=NOW, batch_id="batch"
    )

    assert records[0]["status"] == "NO_VERIFIED_WEB_SOURCE"
    assert records[0]["sources"] == []
    assert records[0]["summary"] == ""
    assert stats["fixtures_with_citations"] == 0


def test_fixture_cache_key_is_provider_independent_for_same_event():
    first = fixture(provider="SportScore", provider_id="sportscore-12")
    second = fixture(provider="iddaa.com", provider_id="iddaa-99")

    assert _fixture_ref(first) == _fixture_ref(second)


def test_constructor_rejects_unbounded_limits():
    with pytest.raises(ValueError):
        GeminiSearchResearcher("key", max_requests=201)
    with pytest.raises(ValueError):
        GeminiSearchResearcher("key", batch_size=0)


def test_daily_report_exposes_match_research_coverage_and_cost_note():
    report = build_daily_report(
        engine_version="8.0",
        generated_at="2026-12-23T20:00:00+00:00",
        football_fixtures=10,
        basketball_fixtures=5,
        eligible=12,
        blocked_quality=3,
        analysis_errors=0,
        saved_predictions=4,
        match_research_summary={
            "status": "PARTIAL",
            "fixtures_total": 15,
            "fixtures_cached_fresh": 2,
            "fixtures_submitted_to_search": 8,
            "fixtures_with_cited_sources": 6,
            "fixtures_without_citations": 9,
            "fixtures_not_processed": 7,
            "requests_attempted": 1,
            "max_requests_per_run": 100,
            "search_queries_count": 12,
            "provider_errors": 1,
            "provider_error_codes": {"HTTP_429": 1},
            "grounding_cost_note": "Billed by generated search query.",
        },
    )

    assert "Gemini Google Search maç araştırması" in report
    assert "Maç bazında kaynakla doğrulanan: 6" in report
    assert "Gemini isteği: 1 / en fazla 100" in report
    assert "Google Search sorgusu (Google tarafından döndürülen): 12" in report
    assert "Gemini hata kodu HTTP_429: 1" in report
    assert "Billed by generated search query." in report
    assert "reports/v8_match_research_latest.html" in report


def test_explicit_no_verified_evidence_marker_never_counts_as_cited_research():
    item = fixture()
    ref = _fixture_ref(item)
    answer = f"MATCH_REF:{ref}\nNO_VERIFIED_WEB_EVIDENCE"
    start = answer.index("NO_VERIFIED_WEB_EVIDENCE")
    payload = {
        "candidates": [{
            "content": {"parts": [{"text": answer}]},
            "groundingMetadata": {
                "groundingChunks": [{
                    "web": {"uri": "https://sports.example", "title": "Source"}
                }],
                "groundingSupports": [{
                    "segment": {
                        "startIndex": start,
                        "endIndex": len(answer),
                        "text": "NO_VERIFIED_WEB_EVIDENCE",
                    },
                    "groundingChunkIndices": [0],
                }],
            },
        }]
    }

    records, stats = GeminiSearchResearcher._parse_batch(
        payload, [(ref, item)], researched_at=NOW, batch_id="no-evidence"
    )

    assert records[0]["status"] == "NO_VERIFIED_WEB_SOURCE"
    assert records[0]["summary"] == ""
    assert records[0]["sources"] == []
    assert stats["fixtures_with_citations"] == 0


def test_non_ascii_fixture_citation_offsets_are_matched_to_exact_segment_text():
    item = fixture(home="Fenerbahçe SK", away="Beşiktaş JK")
    ref = _fixture_ref(item)
    claim = "Fenerbahçe won its latest match."
    answer = f"MATCH_REF:{ref}\n{claim}"
    byte_start = len(answer[: answer.index(claim)].encode("utf-8"))
    byte_end = byte_start + len(claim.encode("utf-8"))
    payload = {
        "candidates": [{
            "content": {"parts": [{"text": answer}]},
            "groundingMetadata": {
                "groundingChunks": [{
                    "web": {"uri": "https://sports.example/turkiye", "title": "Match report"}
                }],
                "groundingSupports": [{
                    "segment": {
                        "startIndex": byte_start,
                        "endIndex": byte_end,
                        "text": claim,
                    },
                    "groundingChunkIndices": [0],
                }],
            },
        }]
    }

    records, _ = GeminiSearchResearcher._parse_batch(
        payload, [(ref, item)], researched_at=NOW, batch_id="unicode"
    )

    assert records[0]["status"] == "SUCCEEDED"
    assert records[0]["summary"] == claim
    assert records[0]["citation_segments"][0]["start"] == 0


def test_cache_compaction_preserves_other_fresh_fixtures_and_removes_expired_rows(tmp_path):
    current = fixture()
    current_ref = _fixture_ref(current)
    previous = fixture("Other Home FC", "Other Away FC", provider_id="previous")
    previous_ref = _fixture_ref(previous)
    payload, _, _ = grounded_response(current_ref)
    stale = {
        "fixture_ref": "expired-fixture",
        "status": "SUCCEEDED",
        "researched_at": (NOW - timedelta(days=1)).isoformat(),
        "sources": [{"url": "https://sports.example/old", "title": "Expired"}],
        "summary": "Expired cache row.",
    }
    previous_cached = {
        "fixture_ref": previous_ref,
        **GeminiSearchResearcher._fixture_payload(previous),
        "status": "SUCCEEDED",
        "researched_at": NOW.isoformat(),
        "batch_id": "previous",
        "summary": "Another fresh cited fixture.",
        "sources": [{"url": "https://sports.example/previous", "title": "Fresh"}],
        "citation_segments": [{
            "start": 0, "end": 29, "text": "Another fresh cited fixture.",
            "sources": [{"url": "https://sports.example/previous", "title": "Fresh"}],
        }],
        "search_queries": ["Other Home FC recent results"],
        "search_suggestions_html": "",
    }
    store = tmp_path / "data" / "match_research.jsonl"
    store.parent.mkdir(parents=True)
    store.write_text(
        json.dumps(stale) + "\n" + json.dumps(previous_cached) + "\n",
        encoding="utf-8",
    )
    researcher = GeminiSearchResearcher(
        "test-secret",
        session=FakeSession([FakeResponse(payload)]),
        batch_size=1,
        max_requests=1,
        pause_seconds=0,
    )

    researcher.research_fixtures(
        [current],
        now=NOW,
        store_path=store,
        reports_dir=tmp_path / "reports",
    )

    cache_rows = [json.loads(line) for line in store.read_text("utf-8").splitlines()]
    refs = {row["fixture_ref"] for row in cache_rows}

    assert refs == {current_ref, previous_ref}
    assert "expired-fixture" not in refs


def test_retry_after_header_is_respected_with_a_bounded_delay(tmp_path):
    item = fixture()
    ref = _fixture_ref(item)
    payload, _, _ = grounded_response(ref)
    limited = FakeResponse({"error": "rate limited"}, status=429)
    limited.headers["Retry-After"] = "30"
    waits = []
    session = FakeSession([limited, FakeResponse(payload)])
    researcher = GeminiSearchResearcher(
        "test-secret",
        session=session,
        batch_size=1,
        max_requests=1,
        pause_seconds=0,
        max_retries=1,
        sleep=waits.append,
    )

    stats = researcher.research_fixtures(
        [item],
        now=NOW,
        store_path=tmp_path / "data" / "research.jsonl",
        reports_dir=tmp_path / "reports",
    )

    assert waits == [30.0]
    assert stats["requests_attempted"] == 1
    assert stats["requests_succeeded"] == 1
    assert stats["fixtures_with_cited_sources"] == 1


def test_quota_error_detail_extracts_daily_metric_and_retry_info():
    response = FakeResponse({
        "error": {
            "code": 429,
            "status": "RESOURCE_EXHAUSTED",
            "message": "Daily quota exhausted. Please retry in 3600s.",
            "details": [
                {
                    "@type": "type.googleapis.com/google.rpc.QuotaFailure",
                    "violations": [{
                        "quotaMetric": "generativelanguage.googleapis.com/generate_content_free_tier_requests",
                        "quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier",
                        "quotaDimensions": {"model": "gemini-test"},
                    }],
                },
                {
                    "@type": "type.googleapis.com/google.rpc.RetryInfo",
                    "retryDelay": "3600s",
                },
            ],
        }
    }, status=429)

    detail = GeminiSearchResearcher._error_detail(response)

    assert detail["status"] == "RESOURCE_EXHAUSTED"
    assert detail["quota_class"] == "DAILY_QUOTA"
    assert detail["quota_violations"][0]["quota_id"] == "GenerateRequestsPerDayPerProjectPerModel-FreeTier"
    assert detail["retry_after_seconds"] == 3600.0


def test_account_quota_message_is_classified_and_not_retried_immediately():
    limited = FakeResponse({
        "error": {
            "code": 429,
            "status": "RESOURCE_EXHAUSTED",
            "message": (
                "You exceeded your current quota, please check your plan and billing details. "
                "For more information on this error, head to: https://aistudio.google.com/docs/rate-limits."
            ),
        }
    }, status=429)
    session = FakeSession([limited])
    researcher = GeminiSearchResearcher(
        "test-secret", session=session, max_retries=2, pause_seconds=0
    )

    response, error = researcher._request("research")

    assert response is None
    assert error == "HTTP_429"
    assert len(session.calls) == 1
    assert researcher.last_error_detail["quota_class"] == "ACCOUNT_QUOTA"


def test_account_quota_message_persists_24_hour_cooldown(tmp_path):
    item = fixture()
    limited = FakeResponse({
        "error": {
            "code": 429,
            "status": "RESOURCE_EXHAUSTED",
            "message": "You exceeded your current quota, please check your plan and billing details.",
        }
    }, status=429)
    first = GeminiSearchResearcher(
        "test-secret", session=FakeSession([limited]), batch_size=1,
        max_requests=1, pause_seconds=0, max_retries=0,
    )
    first_stats = first.research_fixtures(
        [item], now=NOW, store_path=tmp_path / "data" / "research.jsonl",
        reports_dir=tmp_path / "reports",
    )
    assert first_stats["provider_retry_after_utc"] == (NOW + timedelta(days=1)).isoformat()
    assert first_stats["provider_cooldown_reason"] == "ACCOUNT_QUOTA"
    queue_state = json.loads(
        (tmp_path / "data" / "research_queue_state.json").read_text(encoding="utf-8")
    )
    assert queue_state["cooldown_reason"] == "ACCOUNT_QUOTA"

    second_session = FakeSession([])
    second = GeminiSearchResearcher(
        "test-secret", session=second_session, batch_size=1, max_requests=1,
        pause_seconds=0, max_retries=0,
    )
    second_stats = second.research_fixtures(
        [item], now=NOW + timedelta(hours=1),
        store_path=tmp_path / "data" / "research.jsonl",
        reports_dir=tmp_path / "reports",
    )
    assert second_stats["status"] == "COOLDOWN"
    assert second_stats["provider_cooldown_active"] is True
    assert second_stats["provider_cooldown_reason"] == "ACCOUNT_QUOTA"
    assert second_session.calls == []


def test_daily_quota_429_is_not_retried_immediately():
    limited = FakeResponse({
        "error": {
            "code": 429,
            "status": "RESOURCE_EXHAUSTED",
            "message": "Daily quota exhausted.",
            "details": [{
                "@type": "type.googleapis.com/google.rpc.QuotaFailure",
                "violations": [{
                    "quotaMetric": "daily_requests",
                    "quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier",
                    "quotaDimensions": {"model": "gemini-test"},
                }],
            }],
        }
    }, status=429)
    session = FakeSession([limited])
    researcher = GeminiSearchResearcher(
        "test-secret", session=session, max_retries=2, pause_seconds=0
    )

    response, error = researcher._request("research")

    assert response is None
    assert error == "HTTP_429"
    assert len(session.calls) == 1
    assert researcher.last_error_detail["quota_class"] == "DAILY_QUOTA"


def test_quota_429_persists_cooldown_and_skips_next_run(tmp_path):
    item = fixture()
    ref = _fixture_ref(item)
    limited = FakeResponse({
        "error": {
            "code": 429,
            "status": "RESOURCE_EXHAUSTED",
            "message": "Daily quota exhausted.",
            "details": [{
                "@type": "type.googleapis.com/google.rpc.QuotaFailure",
                "violations": [{
                    "quotaMetric": "daily_requests",
                    "quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier",
                    "quotaDimensions": {"model": "gemini-test"},
                }],
            }],
        }
    }, status=429)
    first = GeminiSearchResearcher(
        "test-secret", session=FakeSession([limited]), batch_size=1,
        max_requests=1, pause_seconds=0, max_retries=0,
    )
    first_stats = first.research_fixtures(
        [item], now=NOW, store_path=tmp_path / "data" / "research.jsonl",
        reports_dir=tmp_path / "reports",
    )
    assert first_stats["provider_retry_after_utc"] == (NOW + timedelta(days=1)).isoformat()

    second_session = FakeSession([])
    second = GeminiSearchResearcher(
        "test-secret", session=second_session, batch_size=1, max_requests=1,
        pause_seconds=0, max_retries=0,
    )
    second_stats = second.research_fixtures(
        [item], now=NOW + timedelta(hours=1),
        store_path=tmp_path / "data" / "research.jsonl",
        reports_dir=tmp_path / "reports",
    )
    assert second_stats["status"] == "COOLDOWN"
    assert second_stats["provider_cooldown_active"] is True
    assert second_session.calls == []


def test_429_rotates_the_resumable_queue_on_the_next_run(tmp_path):
    first = fixture(home="First FC", provider_id="first")
    second = fixture(home="Second FC", provider_id="second")
    store = tmp_path / "data" / "research.jsonl"
    reports = tmp_path / "reports"

    first_researcher = GeminiSearchResearcher(
        "test-secret",
        session=FakeSession([FakeResponse({"error": "quota exhausted"}, status=429)]),
        batch_size=1,
        max_requests=1,
        pause_seconds=0,
        max_retries=0,
    )
    first_stats = first_researcher.research_fixtures(
        [first, second],
        now=NOW,
        store_path=store,
        reports_dir=reports,
    )

    queue_state = json.loads((tmp_path / "data" / "research_queue_state.json").read_text())
    assert first_stats["provider_circuit_open"] is True
    assert queue_state["last_attempted_fixture_ref"] == _fixture_ref(first)

    second_payload, _, _ = grounded_response(_fixture_ref(second))
    second_session = FakeSession([FakeResponse(second_payload)])
    second_researcher = GeminiSearchResearcher(
        "test-secret",
        session=second_session,
        batch_size=1,
        max_requests=1,
        pause_seconds=0,
        max_retries=0,
    )
    second_stats = second_researcher.research_fixtures(
        [first, second],
        now=NOW + timedelta(minutes=1),
        store_path=store,
        reports_dir=reports,
    )

    assert second_stats["queue_rotation_applied"] is True
    assert second_stats["queue_previous_cursor"] == _fixture_ref(first)
    assert second_stats["queue_first_pending_fixture_ref"] == _fixture_ref(second)
    assert second_stats["fixtures_submitted_to_search"] == 1
    assert second_stats["fixtures_with_cited_sources"] == 1
    assert len(second_session.calls) == 1
