"""Read-only contract probe for iddaa.com's public sportsbook feed.

No account login, bet placement, or external odds aggregator is used.
"""
from __future__ import annotations
import json
from datetime import datetime, timezone
from typing import Any, Mapping

import requests

BASE = "https://sportsbookv2.iddaa.com/sportsbook"
TIMEOUT = 15


def _get(session: requests.Session, path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    response = session.get(f"{BASE}/{path}", params=dict(params or {}), timeout=TIMEOUT)
    try:
        if response.status_code != 200:
            raise RuntimeError(f"iddaa.com HTTP {response.status_code} for {path}")
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError(f"iddaa.com {path} did not return JSON") from exc
    finally:
        response.close()
    if not isinstance(payload, dict) or payload.get("isSuccess") is not True:
        raise RuntimeError(f"iddaa.com {path} response contract/isSuccess failed")
    return payload


def inspect_contract(events_payload: Mapping[str, Any], competitions_payload: Mapping[str, Any], *, now: datetime) -> dict[str, Any]:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    data = events_payload.get("data")
    events = data.get("events") if isinstance(data, Mapping) else None
    competitions = competitions_payload.get("data")
    if not isinstance(events, list) or not isinstance(competitions, list):
        raise RuntimeError("iddaa.com events/competitions schema is not valid")
    comp_map = {str(row.get("i")): row.get("n") for row in competitions if isinstance(row, Mapping)}
    upcoming, with_markets, market_samples = [], 0, []
    timestamp = now.astimezone(timezone.utc).timestamp()
    for event in events:
        if not isinstance(event, Mapping):
            continue
        event_id, kickoff = event.get("i"), event.get("d")
        if isinstance(event_id, bool) or not isinstance(event_id, (int, str)):
            continue
        if isinstance(kickoff, bool) or not isinstance(kickoff, (int, float)):
            continue
        if kickoff <= timestamp:
            continue
        upcoming.append(event)
        markets = event.get("m")
        if isinstance(markets, list) and markets:
            with_markets += 1
            for market in markets:
                if not isinstance(market, Mapping):
                    continue
                outcomes = market.get("o")
                if not isinstance(outcomes, list):
                    continue
                valid = [o for o in outcomes if isinstance(o, Mapping) and isinstance(o.get("n"), str) and isinstance(o.get("odd"), (int, float)) and not isinstance(o.get("odd"), bool) and 1 < float(o["odd"]) <= 10000]
                if valid and len(market_samples) < 8:
                    market_samples.append({
                        "type": market.get("t"), "subtype": market.get("st"),
                        "special_value": market.get("sov"),
                        "outcomes": [{"name": o["n"], "price": float(o["odd"])} for o in valid[:3]],
                    })
    return {
        "status": "CONTRACT_OK",
        "source": "sportsbookv2.iddaa.com",
        "captured_at": now.astimezone(timezone.utc).isoformat(),
        "events_returned": len(events),
        "competitions_returned": len(competitions),
        "upcoming_events": len(upcoming),
        "upcoming_events_with_markets": with_markets,
        "sample_events": [{
            "event_id": str(e.get("i")), "home": e.get("hn"), "away": e.get("an"),
            "competition": comp_map.get(str(e.get("ci"))),
            "kickoff_utc": datetime.fromtimestamp(float(e["d"]), tz=timezone.utc).isoformat(),
            "markets_count": len(e.get("m", [])) if isinstance(e.get("m"), list) else 0,
            "mbc": e.get("mbc"),
        } for e in upcoming[:5]],
        "sample_markets": market_samples,
    }


def main() -> int:
    now = datetime.now(timezone.utc)
    with requests.Session() as session:
        session.headers.update({"Accept": "application/json", "User-Agent": "QuantitativeRiskEngine/8.0"})
        events = _get(session, "events", {"st": 1, "type": 0, "version": 0})
        competitions = _get(session, "competitions")
    result = inspect_contract(events, competitions, now=now)
    print("IDDAA_COM_CONTRACT " + json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
