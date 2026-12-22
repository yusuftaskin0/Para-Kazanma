"""One-event, bounded live smoke probe for Dino's iddaa_tr odds endpoint.

This deliberately caps the request at one priced event (at most one credit).
It verifies transport, response freshness, bookmaker identity and usable market
structure; it does NOT prove parity with iddaa.com's consumer app/site prices.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.engine.data.dino_markets import DinoMarketsClient
from scripts.engine.errors import DataSourceError


MAX_RESPONSE_AGE = timedelta(minutes=15)


def _parse_utc(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise DataSourceError(f"Dino live probe: {field} eksik.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DataSourceError(f"Dino live probe: {field} geçersiz.") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise DataSourceError(f"Dino live probe: {field} saat dilimi içermiyor.")
    return parsed.astimezone(timezone.utc)


def inspect_live_odds_payload(
    payload: Mapping[str, Any],
    *,
    received_at: datetime,
) -> dict[str, Any]:
    """Validate freshness and iddaa_tr market shape without exposing event data."""
    if received_at.tzinfo is None or received_at.utcoffset() is None:
        raise ValueError("received_at timezone-aware olmalıdır.")
    received_at = received_at.astimezone(timezone.utc)
    as_of = _parse_utc(payload.get("as_of"), "as_of")
    age = received_at - as_of
    if age < -timedelta(minutes=5) or age > MAX_RESPONSE_AGE:
        raise DataSourceError(
            "Dino live probe: as_of güncel değil "
            f"(yaş={int(age.total_seconds())}s; sınır=900s)."
        )

    events = payload.get("events")
    if not isinstance(events, list) or any(not isinstance(row, Mapping) for row in events):
        raise DataSourceError("Dino live probe: events şeması geçersiz.")

    priced_events = 0
    usable_markets = 0
    market_diagnostics: list[dict[str, Any]] = []
    for event in events:
        books = event.get("books")
        if not isinstance(books, list):
            continue
        iddaa_books = [
            book for book in books
            if isinstance(book, Mapping) and book.get("key") == "iddaa_tr"
        ]
        if not iddaa_books:
            continue
        priced_events += 1
        markets = iddaa_books[0].get("markets")
        if not isinstance(markets, list):
            markets = []
        for market in markets:
            if not isinstance(market, Mapping):
                continue
            diagnostic: dict[str, Any] = {
                "key": market.get("key"),
                "period": market.get("period"),
                "main": market.get("main"),
                "paused": market.get("paused"),
                "outcomes_count": 0,
                "valid_prices_count": 0,
                "updated_at_age_seconds": None,
            }
            try:
                updated_at = _parse_utc(market.get("updated_at"), "market.updated_at")
                diagnostic["updated_at_age_seconds"] = int(
                    (received_at - updated_at).total_seconds()
                )
            except DataSourceError:
                updated_at = None
            outcomes = market.get("outcomes")
            if isinstance(outcomes, list):
                diagnostic["outcomes_count"] = len(outcomes)
                for outcome in outcomes:
                    if not isinstance(outcome, Mapping):
                        continue
                    try:
                        price = float(outcome.get("price"))
                    except (TypeError, ValueError, OverflowError):
                        continue
                    if 1.0 < price <= 10000.0:
                        diagnostic["valid_prices_count"] += 1
            market_diagnostics.append(diagnostic)

            if (
                market.get("period") != "game"
                or market.get("main") is not True
                or market.get("paused") is not False
                or updated_at is None
            ):
                continue
            market_age = received_at - updated_at
            if market_age < -timedelta(minutes=5) or market_age > MAX_RESPONSE_AGE:
                continue
            if diagnostic["valid_prices_count"] >= 2:
                usable_markets += 1

    return {
        "status": "PRICED_EVENT" if priced_events and usable_markets else "NO_USABLE_PRICED_EVENT",
        "response_age_seconds": int(age.total_seconds()),
        "events_returned": len(events),
        "iddaa_priced_events": priced_events,
        "usable_markets": usable_markets,
        "market_diagnostics": market_diagnostics[:10],
    }

def exit_code_for_result(result: Mapping[str, Any]) -> int:
    """No upcoming event is neutral; a returned event without usable iddaa_tr prices is a failed probe."""
    if result.get("status") == "PRICED_EVENT":
        return 0
    if result.get("events_returned") == 0:
        return 0
    return 2


def main() -> int:
    api_key = os.getenv("DINO_API_KEY")
    if not api_key:
        print("DINO_LIVE_ODDS_SMOKE " + json.dumps({"status": "MISSING_API_KEY"}))
        return 1

    league = os.getenv("DINO_PROBE_LEAGUE", "epl").strip()
    if not league:
        print("DINO_LIVE_ODDS_SMOKE " + json.dumps({"status": "INVALID_LEAGUE"}))
        return 1

    now = datetime.now(timezone.utc)
    client = DinoMarketsClient(api_key, timeout=20, max_retries=1)
    try:
        payload = client.get_odds(
            league,
            start_after=now.isoformat().replace("+00:00", "Z"),
            start_before=(now + timedelta(days=14)).isoformat().replace("+00:00", "Z"),
            markets=os.getenv("DINO_PROBE_MARKETS", "moneyline,total"),
            limit=1,
        )
        result = inspect_live_odds_payload(
            payload, received_at=datetime.now(timezone.utc)
        )
        result["league"] = league
        result["request_limit"] = 1
        print("DINO_LIVE_ODDS_SMOKE " + json.dumps(result, sort_keys=True))
        return exit_code_for_result(result)
    except Exception as exc:
        print(
            "DINO_LIVE_ODDS_SMOKE "
            + json.dumps({
                "status": "FAILED",
                "error_type": type(exc).__name__,
                "error": str(exc)[:200],
                "league": league,
                "request_limit": 1,
            }, sort_keys=True)
        )
        return 1
    finally:
        client.close()


if __name__ == "__main__":
    raise SystemExit(main())
