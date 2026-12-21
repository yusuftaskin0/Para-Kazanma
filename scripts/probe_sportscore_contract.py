"""Safely verify SportScore list URL -> detail lookup identity for both sports."""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urlsplit

import requests

IDENTITY_KEYS = ("id", "match_id", "matchId", "fixture_id", "fixtureId", "pk")

BASE = "https://sportscore.com"
TIMEOUT = 20
IDENTITY_KEYS = ("id", "match_id", "matchId", "fixture_id", "fixtureId", "pk")


class RateLimitedSession:
    """Serialize direct diagnostic requests to avoid provider-side HTTP 429 bursts."""

    def __init__(
        self,
        session: requests.Session,
        *,
        min_request_interval: float = 1.25,
    ):
        if isinstance(min_request_interval, bool) or not isinstance(min_request_interval, (int, float)) or min_request_interval <= 0:
            raise ValueError("min_request_interval positive olmalıdır.")
        self._session = session
        self._min_request_interval = float(min_request_interval)
        self._next_request_at = 0.0

    @property
    def headers(self):
        return self._session.headers

    def get(self, *args: Any, **kwargs: Any):
        now = time.monotonic()
        delay = self._next_request_at - now
        if delay > 0:
            time.sleep(delay)
        self._next_request_at = time.monotonic() + self._min_request_interval
        return self._session.get(*args, **kwargs)

    def close(self) -> None:
        self._session.close()


def describe(value: Any, depth: int = 0) -> Any:
    if isinstance(value, dict):
        result = {"type": "object", "keys": sorted(str(k) for k in value)}
        if depth < 2:
            result["fields"] = {
                str(k): describe(v, depth + 1)
                for k, v in list(value.items())[:60]
            }
        return result
    if isinstance(value, list):
        result = {"type": "array", "length": len(value)}
        if value:
            result["item"] = describe(value[0], depth + 1)
        return result
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        return {"type": "boolean"}
    if isinstance(value, (int, float)):
        return {"type": "number"}
    return {"type": "string"}


def clean_text(value: Any) -> str | None:
    return value.strip().casefold() if isinstance(value, str) and value.strip() else None


def normalized_time(value: Any) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            return None
        return parsed.astimezone(timezone.utc).isoformat()
    except ValueError:
        return None


def detail_lookup(
    session: requests.Session, sport: str, candidate: str, mode: str,
    summary: dict[str, Any],
) -> dict[str, Any]:
    try:
        response = session.get(
            BASE + "/api/widget/match/",
            params={"sport": sport, mode: candidate},
            timeout=TIMEOUT,
        )
        status = response.status_code
        if status != 200:
            return {"sport": sport, "lookup_mode": mode, "http_status": status}
        payload = response.json()
        match = payload.get("match") if isinstance(payload, dict) else None
        if not isinstance(match, dict):
            return {
                "sport": sport, "lookup_mode": mode, "http_status": status,
                "detail_match_object": False, "response_keys": sorted(payload) if isinstance(payload, dict) else [],
            }
        provider_id = match.get("id")
        provider_slug = match.get("slug")
        returned_url = match.get("url")
        raw_status = match.get("status") or match.get("match_status") or match.get("matchStatus")
        if isinstance(raw_status, dict):
            raw_status = raw_status.get("name") or raw_status.get("short") or raw_status.get("type")
        raw_score = match.get("score")
        score_keys = sorted(raw_score.keys()) if isinstance(raw_score, dict) else []
        direct_score_fields = [
            key for key in ("home_score", "away_score", "homeScore", "awayScore", "score_home", "score_away")
            if key in match
        ]
        url_parts = [p for p in urlsplit(returned_url if isinstance(returned_url, str) else "").path.split("/") if p]
        return {
            "sport": sport,
            "lookup_mode": mode,
            "http_status": status,
            "detail_match_object": True,
            "identity_field_types": {
                key: type(match[key]).__name__
                for key in IDENTITY_KEYS if key in match
            },
            "provider_id_present": provider_id is not None and str(provider_id).strip() != "",
            "provider_slug_present": provider_slug is not None and str(provider_slug).strip() != "",
            "provider_id_matches_candidate": mode == "id" and str(provider_id) == candidate,
            "detail_url_final_segment_present": bool(url_parts),
            "match_key_count": len(match),
            "detail_status": raw_status,
            "detail_score_keys": score_keys,
            "detail_direct_score_fields": direct_score_fields,
            "has_both_scores": (
                len(score_keys) >= 2 or {"home_score", "away_score"}.issubset(direct_score_fields)
                or {"homeScore", "awayScore"}.issubset(direct_score_fields)
                or {"score_home", "score_away"}.issubset(direct_score_fields)
            ),
            "same_home_team": clean_text(summary.get("home")) == clean_text(match.get("home")),
            "same_away_team": clean_text(summary.get("away")) == clean_text(match.get("away")),
            "same_competition": clean_text(summary.get("competition")) == clean_text(match.get("competition")),
            "same_kickoff": normalized_time(summary.get("time")) == normalized_time(match.get("time")),
            "all_event_fields_match": all((
                clean_text(summary.get("home")) is not None,
                clean_text(summary.get("home")) == clean_text(match.get("home")),
                clean_text(summary.get("away")) is not None,
                clean_text(summary.get("away")) == clean_text(match.get("away")),
                clean_text(summary.get("competition")) is not None,
                clean_text(summary.get("competition")) == clean_text(match.get("competition")),
                normalized_time(summary.get("time")) is not None,
                normalized_time(summary.get("time")) == normalized_time(match.get("time")),
            )),
        }
    except Exception as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        return {"sport": sport, "lookup_mode": mode, "http_status": status, "error_type": type(exc).__name__}


def inspect_list(session: requests.Session, sport: str, path: str, params: dict[str, Any]) -> None:
    print(f"\n## {sport}: {path}")
    try:
        response = session.get(BASE + path, params=params, timeout=TIMEOUT)
        print(json.dumps({"http_status": response.status_code, "content_type": response.headers.get("content-type")}))
        response.raise_for_status()
        payload = response.json()
        matches = payload.get("matches", []) if isinstance(payload, dict) else []
        print(json.dumps({
            "envelope_keys": sorted(payload) if isinstance(payload, dict) else [],
            "sample_count": min(len(matches), 3) if isinstance(matches, list) else 0,
            "first_record_keys": sorted(matches[0]) if isinstance(matches, list) and matches and isinstance(matches[0], dict) else [],
        }))
        for raw in matches[:3] if isinstance(matches, list) else []:
            url = raw.get("url") if isinstance(raw, dict) else None
            if not isinstance(url, str):
                print(json.dumps({"sport": sport, "url_present": False}))
                continue
            parsed = urlsplit(url if "://" in url else BASE + url)
            segments = [p for p in parsed.path.split("/") if p]
            candidate = segments[-1] if segments else ""
            if not parsed.netloc.endswith("sportscore.com") or not re.fullmatch(r"[A-Za-z0-9_-]{6,100}", candidate):
                print(json.dumps({"sport": sport, "url_host_valid": parsed.netloc.endswith("sportscore.com"), "candidate_shape_valid": False}))
                continue
            # Check both officially documented query forms. Values are never printed.
            by_id = detail_lookup(session, sport, candidate, "id", raw)
            by_slug = detail_lookup(session, sport, candidate, "slug", raw)
            print("DETAIL_LOOKUP " + json.dumps({
                "sport": sport,
                "url_candidate_length": len(candidate),
                "id_lookup": by_id,
                "slug_lookup": by_slug,
            }, ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"sport": sport, "error_type": type(exc).__name__, "message": str(exc).split("?", 1)[0][:180]}))



def inspect_production_resolver(sport: str, match_date: str) -> None:
    """Exercise the exact resolver used by V8 against current provider fixtures."""
    repository_root = Path(__file__).resolve().parents[1]
    if str(repository_root) not in sys.path:
        sys.path.insert(0, str(repository_root))
    from scripts.sportscore_client import SportScoreClient

    client = SportScoreClient(
        timeout=TIMEOUT,
        max_retries=2,
        min_request_interval=1.25,
    )
    try:
        rows = client.get_fixtures(
            sport=sport,
            match_date=match_date,
            status="upcoming",
            limit=5,
        )
        resolver_error = None
        try:
            resolved = client.resolve_fixture_identities(sport, rows)
        except Exception as exc:
            resolver_error = type(exc).__name__
            resolved = []
        # Basketball slugs can be shared across season meetings. Check whether
        # the documented team-schedule endpoint exposes an exact provider ID.
        team_cache = {}
        team_schedule_exact_ids = set()
        team_schedule_lookups = 0
        team_schedule_errors = 0
        for row in rows:
            for side in ("home", "away"):
                team_slug = row.get(f"{side}_slug")
                if not isinstance(team_slug, str) or not team_slug.strip():
                    continue
                cache_key = (sport, team_slug.strip())
                if cache_key not in team_cache:
                    team_schedule_lookups += 1
                    try:
                        payload = client.get_team_matches(
                            sport, team_slug.strip(), limit=30
                        )
                        team_cache[cache_key] = client._extract_list(
                            payload, ("matches", "fixtures", "results")
                        )
                    except Exception:
                        team_cache[cache_key] = []
                        team_schedule_errors += 1
                found_exact = False
                for scheduled in team_cache[cache_key]:
                    provider_id = client._get_match_identity(scheduled)
                    if provider_id is not None and client._same_fixture_event(row, scheduled):
                        team_schedule_exact_ids.add(provider_id)
                        found_exact = True
                        break
                if found_exact:
                    break
        missing_ids = [
            row for row in resolved
            if not any(
                row.get(key) is not None and str(row.get(key)).strip()
                for key in IDENTITY_KEYS
            )
        ]
        incomplete = [
            row for row in resolved
            if not all(
                isinstance(row.get(key), str) and row.get(key).strip()
                for key in ("home", "away", "competition")
            ) or client._identity_time(row.get("time")) is None
        ]
        result = {
            "sport": sport,
            "source_rows": len(rows),
            "resolved_rows": len(resolved),
            "resolver_error_type": resolver_error,
            "team_schedule_lookups": team_schedule_lookups,
            "team_schedule_errors": team_schedule_errors,
            "team_schedule_exact_ids_found": len(team_schedule_exact_ids),
            "rejected_rows": len(rows) - len(resolved),
            "all_resolved_rows_have_provider_id": not missing_ids,
            "resolved_event_fields_complete": not incomplete,
            "s_field_present": any("s" in row for row in rows),
            "s_field_used_as_identity": False,
        }
        print("PRODUCTION_RESOLVER " + json.dumps(result, ensure_ascii=False))
        if rows and (not resolved or missing_ids or incomplete):
            raise RuntimeError(
                f"{sport} production resolver did not validate every returned fixture."
            )
    finally:
        client.close()


def inspect_openapi(session: requests.Session) -> None:
    print("\n## Official OpenAPI contract")
    try:
        response = session.get(BASE + "/developers/openapi.yaml", timeout=TIMEOUT)
        response.raise_for_status()
        lines = response.text.splitlines()
        print("\n".join(f"{i + 1}: {line[:220]}" for i, line in enumerate(lines[60:128], 60)))
    except Exception as exc:
        print(json.dumps({"error_type": type(exc).__name__}))


def main() -> int:
    today_date = datetime.now(timezone.utc).date()
    today = today_date.isoformat()
    yesterday = (today_date - timedelta(days=1)).isoformat()
    raw_session = requests.Session()
    raw_session.headers.update({
        "Accept": "application/json",
        "User-Agent": "QuantitativeRiskEngine/8.0-provider-contract-probe",
    })
    session = RateLimitedSession(raw_session, min_request_interval=1.25)
    for sport in ("football", "basketball"):
        inspect_list(
            session, sport, "/api/v1/fixtures/",
            {"sport": sport, "date": today, "status": "upcoming", "limit": 5},
        )
        inspect_list(
            session, sport, "/api/v1/fixtures/",
            {"sport": sport, "date": yesterday, "status": "finished", "limit": 5},
        )
        inspect_list(
            session, sport, "/api/widget/matches/",
            {"sport": sport, "limit": 5},
        )
    for sport in ("football", "basketball"):
        inspect_production_resolver(sport, today)
    inspect_openapi(session)
    session.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
