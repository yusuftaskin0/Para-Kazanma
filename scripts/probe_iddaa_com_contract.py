"""Read-only contract probe for iddaa.com's public sportsbook feeds."""
from __future__ import annotations
import json
from collections import Counter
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


def inspect_contract(events_by_sport: Mapping[str, Mapping[str, Any]], competitions_payload: Mapping[str, Any], market_config_payload: Mapping[str, Any], *, now: datetime) -> dict[str, Any]:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    competitions = competitions_payload.get("data")
    if not isinstance(competitions, list):
        raise RuntimeError("iddaa.com competitions schema is not valid")
    comp_map = {
        str(row.get("i")): {"name": row.get("n"), "sport_id": str(row.get("si", ""))}
        for row in competitions if isinstance(row, Mapping)
    }
    sport_counts = dict(Counter(row["sport_id"] for row in comp_map.values()))
    config_data = market_config_payload.get("data")
    market_config = config_data.get("m") if isinstance(config_data, Mapping) else None
    if not isinstance(market_config, Mapping):
        raise RuntimeError("iddaa.com market config schema is not valid")
    timestamp = now.astimezone(timezone.utc).timestamp()
    by_sport = {}
    observed_market_codes = set()
    for sport_id, payload in events_by_sport.items():
        data = payload.get("data")
        events = data.get("events") if isinstance(data, Mapping) else None
        if not isinstance(events, list):
            raise RuntimeError(f"iddaa.com events schema invalid for sport_id={sport_id}")
        upcoming, with_markets, market_samples = [], 0, []
        for event in events:
            if not isinstance(event, Mapping):
                continue
            event_id, kickoff = event.get("i"), event.get("d")
            if isinstance(event_id, bool) or not isinstance(event_id, (int, str)):
                continue
            if isinstance(kickoff, bool) or not isinstance(kickoff, (int, float)) or kickoff <= timestamp:
                continue
            upcoming.append(event)
            markets = event.get("m")
            if isinstance(markets, list) and markets:
                observed_market_codes.update(str(m.get("t")) + "_" + str(m.get("st")) for m in markets if isinstance(m, Mapping))
                with_markets += 1
                for market in markets:
                    if not isinstance(market, Mapping) or not isinstance(market.get("o"), list):
                        continue
                    valid = [o for o in market["o"] if isinstance(o, Mapping) and isinstance(o.get("n"), str) and isinstance(o.get("odd"), (int, float)) and not isinstance(o.get("odd"), bool) and 1 < float(o["odd"]) <= 10000]
                    if valid and len(market_samples) < 8:
                        market_samples.append({
                            "type": market.get("t"), "subtype": market.get("st"),
                            "special_value": market.get("sov"),
                            "outcomes": [{"name": o["n"], "price": float(o["odd"])} for o in valid[:3]],
                        })
        by_sport[sport_id] = {
            "events_returned": len(events), "upcoming_events": len(upcoming),
            "upcoming_events_with_markets": with_markets,
            "sample_events": [{
                "event_id": str(e.get("i")), "home": e.get("hn"), "away": e.get("an"),
                "competition": comp_map.get(str(e.get("ci")), {}).get("name"),
                "competition_sport_id": comp_map.get(str(e.get("ci")), {}).get("sport_id"),
                "kickoff_utc": datetime.fromtimestamp(float(e["d"]), tz=timezone.utc).isoformat(),
                "markets_count": len(e.get("m", [])) if isinstance(e.get("m"), list) else 0,
                "mbc": e.get("mbc"),
            } for e in upcoming[:5]],
            "sample_markets": market_samples,
        }
    return {
        "status": "CONTRACT_OK", "source": "sportsbookv2.iddaa.com",
        "captured_at": now.astimezone(timezone.utc).isoformat(),
        "competitions_returned": len(competitions),
        "competition_sport_ids": sport_counts,
        "competition_catalogue": sorted(
            [
                {"id": str(row.get("i")), "name": row.get("n"), "sport_id": str(row.get("si", ""))}
                for row in competitions
                if isinstance(row, Mapping) and isinstance(row.get("n"), str)
            ],
            key=lambda row: (row["sport_id"], row["name"].casefold(), row["id"]),
        ),
        "market_catalog": {key: market_config.get(key, {}).get("n") if isinstance(market_config.get(key), Mapping) else None for key in sorted(observed_market_codes)},
        "by_sport_query": by_sport,
    }


def main() -> int:
    now = datetime.now(timezone.utc)
    with requests.Session() as session:
        session.headers.update({"Accept": "application/json", "User-Agent": "QuantitativeRiskEngine/8.0"})
        events = {str(sport_id): _get(session, "events", {"st": sport_id, "type": 0, "version": 0}) for sport_id in (1, 2)}
        competitions = _get(session, "competitions")
        market_config = _get(session, "get_market_config")
        event_type_probes = {}
        comp_rows = competitions.get("data", [])
        comp_by_id = {str(row.get("i")): row.get("n") for row in comp_rows if isinstance(row, Mapping)}
        for sport_id in (1, 2):
            for event_type in (1, 2):
                payload = _get(session, "events", {"st": sport_id, "type": event_type, "version": 0})
                data = payload.get("data")
                rows = data.get("events") if isinstance(data, Mapping) else None
                if not isinstance(rows, list):
                    raise RuntimeError(f"iddaa.com event type schema invalid: sport={sport_id}, type={event_type}")
                samples = []
                for event in rows[:5]:
                    if not isinstance(event, Mapping):
                        continue
                    kickoff = event.get("d")
                    try:
                        kickoff_utc = datetime.fromtimestamp(float(kickoff), tz=timezone.utc).isoformat()
                    except (TypeError, ValueError, OverflowError, OSError):
                        kickoff_utc = None
                    samples.append({
                        "event_id": str(event.get("i")), "home": event.get("hn"),
                        "away": event.get("an"), "competition": comp_by_id.get(str(event.get("ci"))),
                        "kickoff_utc": kickoff_utc, "mbc": event.get("mbc"),
                        "score_fields": sorted(key for key in event if "score" in str(key).casefold()),
                        "status_fields": sorted(key for key in event if "status" in str(key).casefold()),
                    })
                event_type_probes[f"{sport_id}:{event_type}"] = {
                    "events_returned": len(rows), "sample_events": samples,
                }
    result = inspect_contract(events, competitions, market_config, now=now)
    result["event_type_probes"] = event_type_probes
    print("IDDAA_COM_CONTRACT " + json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
