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


def inspect_contract(
    events_by_sport: Mapping[str, Mapping[str, Any]],
    competitions_payload: Mapping[str, Any],
    market_config_payload: Mapping[str, Any],
    *,
    now: datetime,
) -> dict[str, Any]:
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
    by_sport_query: dict[str, Any] = {}
    observed_market_codes: set[str] = set()
    query_errors: list[dict[str, Any]] = []
    for query_key, payload in events_by_sport.items():
        if not isinstance(payload, Mapping) or payload.get("probe_error"):
            error = str(payload.get("probe_error", "invalid query response")) if isinstance(payload, Mapping) else "invalid query response"
            query_errors.append({"query": query_key, "error": error[:240]})
            by_sport_query[query_key] = {"status": "QUERY_FAILED", "error": error[:240]}
            continue
        parts = query_key.split(":type=", 1)
        sport_id = parts[0]
        event_type = int(parts[1]) if len(parts) == 2 and parts[1].isdigit() else 0
        data = payload.get("data")
        events = data.get("events") if isinstance(data, Mapping) else None
        if not isinstance(events, list):
            query_errors.append({"query": query_key, "error": "events schema invalid"})
            by_sport_query[query_key] = {"status": "INVALID_SCHEMA"}
            continue
        upcoming, with_markets, market_samples = [], 0, []
        mbs_counts: Counter[str] = Counter()
        for event in events:
            if not isinstance(event, Mapping):
                continue
            event_id, kickoff = event.get("i"), event.get("d")
            if isinstance(event_id, bool) or not isinstance(event_id, (int, str)):
                continue
            if isinstance(kickoff, bool) or not isinstance(kickoff, (int, float)) or kickoff <= timestamp:
                continue
            upcoming.append(event)
            raw_mbs = event.get("mbc")
            mbs_key = "missing" if "mbc" not in event else f"{type(raw_mbs).__name__}:{raw_mbs!r}"
            mbs_counts[mbs_key] += 1
            markets = event.get("m")
            if isinstance(markets, list) and markets:
                observed_market_codes.update(
                    str(m.get("t")) + "_" + str(m.get("st"))
                    for m in markets if isinstance(m, Mapping)
                )
                with_markets += 1
                for market in markets:
                    if not isinstance(market, Mapping) or not isinstance(market.get("o"), list):
                        continue
                    valid = [
                        o for o in market["o"]
                        if isinstance(o, Mapping)
                        and isinstance(o.get("n"), str)
                        and isinstance(o.get("odd"), (int, float))
                        and not isinstance(o.get("odd"), bool)
                        and 1 < float(o["odd"]) <= 10000
                    ]
                    if valid and len(market_samples) < 8:
                        market_samples.append({
                            "type": market.get("t"), "subtype": market.get("st"),
                            "special_value": market.get("sov"),
                            "outcomes": [{"name": o["n"], "price": float(o["odd"])} for o in valid[:3]],
                        })
        by_sport_query[query_key] = {
            "status": "OK",
            "sport_id": sport_id,
            "event_type": event_type,
            "events_returned": len(events),
            "upcoming_events": len(upcoming),
            "upcoming_events_mbs_one": sum(
                1 for event in upcoming
                if type(event.get("mbc")) is int and event.get("mbc") == 1
            ),
            "mbs_value_counts": dict(sorted(mbs_counts.items())),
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
    required_queries = {"1:type=0", "2:type=0"}
    missing_required = sorted(required_queries - set(events_by_sport))
    if missing_required:
        query_errors.append({"query": "required", "error": f"missing default event queries: {missing_required}"})
    failed_required = sorted(
        query for query in required_queries
        if by_sport_query.get(query, {}).get("status") != "OK"
    )
    return {
        "status": (
            "CONTRACT_FAILED" if failed_required
            else "CONTRACT_PARTIAL" if query_errors
            else "CONTRACT_OK"
        ),
        "required_query_failures": failed_required,
        "source": "sportsbookv2.iddaa.com",
        "captured_at": now.astimezone(timezone.utc).isoformat(),
        "event_type_probe_values": sorted({
            int(key.split(":type=", 1)[1])
            for key in events_by_sport
            if ":type=" in key and key.split(":type=", 1)[1].isdigit()
        }),
        "query_errors": query_errors,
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
        "market_catalog": {
            key: market_config.get(key, {}).get("n")
            if isinstance(market_config.get(key), Mapping) else None
            for key in sorted(observed_market_codes)
        },
        "by_sport_query": by_sport_query,
    }

def _summarize_type_one_details(
    events_by_sport: Mapping[str, Mapping[str, Any]],
    details: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    """Inspect a bounded sample of type=1 MBS=1 detail records; never price them."""
    summary: dict[str, Any] = {
        "diagnostic_only": True,
        "requested": len(details),
        "identity_verified": 0,
        "event_identity_verified": 0,
        "mbs_verified": 0,
        "request_failed": 0,
        "with_markets": 0,
        "with_valid_prices": 0,
        "usable_detail_samples": 0,
        "samples": [],
    }
    for key, payload in details.items():
        sport_id, _, event_id = key.partition(":")
        feed = events_by_sport.get(f"{sport_id}:type=1", {})
        feed_data = feed.get("data") if isinstance(feed, Mapping) else None
        feed_events = feed_data.get("events") if isinstance(feed_data, Mapping) else []
        source_event = next(
            (
                row for row in feed_events
                if isinstance(row, Mapping) and str(row.get("i")) == event_id
            ),
            None,
        )
        source_mbs = source_event.get("mbc") if isinstance(source_event, Mapping) else None
        if not isinstance(payload, Mapping) or payload.get("probe_error"):
            outcome = "REQUEST_FAILED"
            summary["request_failed"] += 1
            data: Mapping[str, Any] = {}
        else:
            raw_data = payload.get("data")
            data = raw_data if isinstance(raw_data, Mapping) else {}
            returned_id = data.get("i", data.get("id"))
            identity_ok = (
                source_event is not None
                and returned_id is not None
                and str(returned_id).strip() == event_id
            )
            def normalized_name(value: Any) -> str | None:
                if not isinstance(value, str) or not value.strip():
                    return None
                return " ".join(value.casefold().split())
            source_kickoff = source_event.get("d") if isinstance(source_event, Mapping) else None
            detail_kickoff = data.get("d")
            fixture_fields_ok = (
                source_event is not None
                and normalized_name(data.get("hn")) == normalized_name(source_event.get("hn"))
                and normalized_name(data.get("an")) == normalized_name(source_event.get("an"))
                and data.get("ci") == source_event.get("ci")
                and isinstance(source_kickoff, (int, float))
                and not isinstance(source_kickoff, bool)
                and isinstance(detail_kickoff, (int, float))
                and not isinstance(detail_kickoff, bool)
                and abs(float(detail_kickoff) - float(source_kickoff)) <= 300
            )
            detail_mbs = data.get("mbc")
            mbs_ok = (
                type(source_mbs) is int and source_mbs == 1
                and type(detail_mbs) is int and detail_mbs == source_mbs
            )
            markets = data.get("m")
            market_rows = markets if isinstance(markets, list) else []
            valid_price_count = 0
            for market in market_rows:
                if not isinstance(market, Mapping):
                    continue
                outcomes = market.get("o")
                if not isinstance(outcomes, list):
                    continue
                valid_price_count += sum(
                    1 for outcome in outcomes
                    if isinstance(outcome, Mapping)
                    and isinstance(outcome.get("odd"), (int, float))
                    and not isinstance(outcome.get("odd"), bool)
                    and 1 < float(outcome["odd"]) <= 10000
                )
            has_markets = bool(market_rows)
            has_prices = valid_price_count > 0
            if identity_ok:
                summary["identity_verified"] += 1
            if fixture_fields_ok:
                summary["event_identity_verified"] += 1
            if mbs_ok:
                summary["mbs_verified"] += 1
            if has_markets:
                summary["with_markets"] += 1
            if has_prices:
                summary["with_valid_prices"] += 1
            usable = identity_ok and fixture_fields_ok and mbs_ok and has_prices
            if usable:
                summary["usable_detail_samples"] += 1
            outcome = (
                "EXACT_ID_MBS1_FIXTURE_FIELDS_PRICED_DETAIL" if usable
                else "DETAIL_HAS_NO_VALID_PRICES" if identity_ok and fixture_fields_ok and mbs_ok
                else "DETAIL_IDENTITY_OR_MBS_NOT_VERIFIED"
            )
        if len(summary["samples"]) < 10:
            summary["samples"].append({
                "sport_id": sport_id,
                "event_id": event_id,
                "source_mbs": source_mbs,
                "detail_mbs": data.get("mbc"),
                "detail_market_count": len(data.get("m", [])) if isinstance(data.get("m"), list) else 0,
                "outcome": outcome,
            })
    return summary


def _type_one_detail_candidates(
    events_by_sport: Mapping[str, Mapping[str, Any]],
    *,
    now: datetime,
    per_sport: int = 5,
) -> list[tuple[str, str]]:
    """Choose the next exact-ID MBS=1 type=1 fixtures for a read-only detail probe."""
    reference = now.astimezone(timezone.utc).timestamp()
    selected: list[tuple[str, str]] = []
    for sport_id in ("1", "2"):
        payload = events_by_sport.get(f"{sport_id}:type=1", {})
        data = payload.get("data") if isinstance(payload, Mapping) else None
        events = data.get("events") if isinstance(data, Mapping) else []
        candidates = [
            row for row in events
            if isinstance(row, Mapping)
            and type(row.get("mbc")) is int and row.get("mbc") == 1
            and isinstance(row.get("i"), (str, int))
            and not isinstance(row.get("i"), bool)
            and str(row.get("i")).strip()
            and isinstance(row.get("d"), (int, float))
            and not isinstance(row.get("d"), bool)
            and float(row["d"]) > reference
        ]
        candidates.sort(key=lambda row: float(row["d"]))
        selected.extend(
            (sport_id, str(row["i"]).strip()) for row in candidates[:per_sport]
        )
    return selected


def _fetch_type_one_details(
    session: requests.Session,
    events_by_sport: Mapping[str, Mapping[str, Any]],
    *,
    now: datetime,
) -> dict[str, Any]:
    """Fetch a bounded set of exact type=1 MBS=1 detail records in the live session."""
    details: dict[str, Any] = {}
    for sport_id, event_id in _type_one_detail_candidates(events_by_sport, now=now):
        key = f"{sport_id}:{event_id}"
        try:
            details[key] = _get(session, f"event/{event_id}")
        except Exception as exc:
            details[key] = {
                "probe_error": f"{type(exc).__name__}: {str(exc)[:200]}"
            }
    return details


def main() -> int:
    now = datetime.now(timezone.utc)
    events: dict[str, Any] = {}
    with requests.Session() as session:
        session.headers.update({"Accept": "application/json", "User-Agent": "QuantitativeRiskEngine/8.0"})
        # Read-only contract probe: compare the documented default type=0 with
        # a small range of numeric event-type filters. No non-default response
        # is ever passed into production pricing or betting logic.
        for sport_id in (1, 2):
            for event_type in range(5):
                query_key = f"{sport_id}:type={event_type}"
                try:
                    events[query_key] = _get(
                        session, "events",
                        {"st": sport_id, "type": event_type, "version": 0},
                    )
                except Exception as exc:
                    events[query_key] = {"probe_error": f"{type(exc).__name__}: {str(exc)[:200]}"}
        competitions = _get(session, "competitions")
        market_config = _get(session, "get_market_config")
        # Detail requests must reuse the still-open HTTP session.
        type_one_details = _fetch_type_one_details(session, events, now=now)
    result = inspect_contract(events, competitions, market_config, now=now)
    result["type_one_event_detail_probe"] = _summarize_type_one_details(
        events, type_one_details
    )
    print("IDDAA_COM_CONTRACT " + json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 1 if result["status"] == "CONTRACT_FAILED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
