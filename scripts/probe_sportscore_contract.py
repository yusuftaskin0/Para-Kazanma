"""Safely inspect SportScore endpoint response shapes without logging payload values."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Any

import requests

BASE = "https://sportscore.com"
TIMEOUT = 20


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


def inspect_openapi(text: str) -> None:
    lines = text.splitlines()
    patterns = (
        re.compile(r"^\\s*/api/"),
        re.compile(r"^\\s*(?:operationId|summary|properties|parameters|responses|schemas):"),
        re.compile(r"^\\s*[\\w-]*(?:id|Id|ID)[\\w-]*:"),
    )
    selected = []
    for index, line in enumerate(lines):
        if any(pattern.search(line) for pattern in patterns):
            selected.append(f"{index + 1}: {line[:180]}")
    print("\\n".join(selected[:160]) if selected else "No endpoint/property declarations matched.")


def probe(session: requests.Session, label: str, path: str, params: dict[str, Any]) -> None:
    print(f"\\n## {label}")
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
    except Exception as exc:
        # Never print request headers, query values, response body, or credentials.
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
        probe(session, f"{sport}: undocumented fixtures endpoint",
              "/api/v1/fixtures/",
              {"sport": sport, "date": today, "status": "upcoming", "limit": 5})
        probe(session, f"{sport}: documented widget matches endpoint",
              "/api/widget/matches/", {"sport": sport, "limit": 5})

    probe(session, "official OpenAPI contract", "/developers/openapi.yaml", {})
    session.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
