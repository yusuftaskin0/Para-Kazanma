"""Safely inspect SportScore match identity contract without logging payload values."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlsplit

import requests

BASE = "https://sportscore.com"
TIMEOUT = 20
IDENTITY_KEYS = ("id", "match_id", "matchId", "fixture_id", "fixtureId", "pk")


def describe(value: Any, depth: int = 0) -> Any:
    if isinstance(value, dict):
        result = {"type": "object", "keys": sorted(str(k) for k in value.keys())}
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


def find_match_objects(value: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(value, dict):
        if any(k in value for k in ("home", "away", "home_team", "away_team")):
            found.append(value)
        for child in value.values():
            found.extend(find_match_objects(child))
    elif isinstance(value, list):
        for child in value[:10]:
            found.extend(find_match_objects(child))
    return found


def inspect_detail_by_url_candidate(
    session: requests.Session, sport: str, raw_url: Any
) -> None:
    if not isinstance(raw_url, str) or not raw_url:
        return
    parsed = urlsplit(raw_url if "://" in raw_url else BASE + raw_url)
    parts = [part for part in parsed.path.split("/") if part]
    if not parsed.netloc.endswith("sportscore.com") or not parts:
        return
    candidate = parts[-1]
    if not re.fullmatch(r"[A-Za-z0-9_-]{6,80}", candidate):
        return
    try:
        response = session.get(
            BASE + "/api/widget/match/",
            params={"sport": sport, "id": candidate},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        payload = response.json()
        matches = find_match_objects(payload)
        echo = any(
            str(obj.get("id", "")) == candidate
            or str(obj.get("match_id", "")) == candidate
            or str(obj.get("matchId", "")) == candidate
            for obj in matches
        )
        identity_shapes = []
        for obj in matches[:3]:
            identity_shapes.append({
                key: type(obj.get(key)).__name__
                for key in IDENTITY_KEYS
                if key in obj
            })
        print("DETAIL_LOOKUP_BY_URL_LAST_SEGMENT " + json.dumps({
            "sport": sport,
            "http_status": response.status_code,
            "response_shape": describe(payload),
            "match_objects_found": len(matches),
            "identity_field_types": identity_shapes,
            "returned_identity_echoes_requested_candidate": echo,
        }, ensure_ascii=False))
    except Exception as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        print("DETAIL_LOOKUP_BY_URL_LAST_SEGMENT " + json.dumps({
            "sport": sport,
            "http_status": status,
            "error_type": type(exc).__name__,
        }, ensure_ascii=False))


def inspect_match_urls(session: requests.Session, sport: str, payload: Any) -> None:
    """Print URL structure and test whether its final segment resolves as a provider ID."""
    if not isinstance(payload, dict):
        return
    matches = payload.get("matches")
    if not isinstance(matches, list) or not matches:
        return
    samples = []
    for match in matches[:3]:
        if not isinstance(match, dict):
            continue
        raw_url = match.get("url")
        if not isinstance(raw_url, str) or not raw_url:
            samples.append({"url_field_type": type(raw_url).__name__})
            continue
        parsed = urlsplit(raw_url if "://" in raw_url else BASE + raw_url)
        segments = [part for part in parsed.path.split("/") if part]
        samples.append({
            "url_field_type": "string",
            "host_is_sportscore": parsed.netloc.endswith("sportscore.com"),
            "path_segment_count": len(segments),
            "path_segment_lengths": [len(part) for part in segments],
            "last_segment_length": len(segments[-1]) if segments else 0,
            "last_segment_is_alphanumeric": bool(
                segments and re.fullmatch(r"[A-Za-z0-9_-]+", segments[-1])
            ),
            "query_present": bool(parsed.query),
        })
        inspect_detail_by_url_candidate(session, sport, raw_url)
    print("URL_STRUCTURE_ONLY " + json.dumps(samples, ensure_ascii=False))


def inspect_openapi(text: str) -> None:
    lines = text.splitlines()
    print("OPENAPI_SCHEMA_CONTEXT")
    for start, end in ((35, 132), (195, 235)):
        print(f"--- lines {start}-{end} ---")
        print("\n".join(
            f"{i + 1}: {line[:220]}"
            for i, line in enumerate(lines[start - 1:end], start - 1)
        ))


def probe(
    session: requests.Session, label: str, path: str, params: dict[str, Any],
    sport: str | None = None,
) -> None:
    print(f"\n## {label}")
    try:
        response = session.get(BASE + path, params=params, timeout=TIMEOUT)
        print(json.dumps({
            "url_path": path,
            "http_status": response.status_code,
            "content_type": response.headers.get("content-type"),
        }, ensure_ascii=False))
        response.raise_for_status()
        if path.endswith(".yaml") or "yaml" in response.headers.get("content-type", ""):
            inspect_openapi(response.text)
            return
        payload = response.json()
        print(json.dumps(describe(payload), ensure_ascii=False, indent=2))
        if sport:
            inspect_match_urls(session, sport, payload)
    except Exception as exc:
        print(json.dumps({
            "error_type": type(exc).__name__,
            "message": str(exc).split("?", 1)[0][:240],
        }, ensure_ascii=False))


def main() -> int:
    today = datetime.now(timezone.utc).date().isoformat()
    session = requests.Session()
    session.headers.update({
        "Accept": "application/json",
        "User-Agent": "QuantitativeRiskEngine/8.0-provider-contract-probe",
    })

    for sport in ("football", "basketball"):
        probe(
            session, f"{sport}: fixtures endpoint", "/api/v1/fixtures/",
            {"sport": sport, "date": today, "status": "upcoming", "limit": 5},
            sport,
        )
        probe(
            session, f"{sport}: widget matches endpoint", "/api/widget/matches/",
            {"sport": sport, "limit": 5}, sport,
        )

    probe(session, "official OpenAPI contract", "/developers/openapi.yaml", {})
    session.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
