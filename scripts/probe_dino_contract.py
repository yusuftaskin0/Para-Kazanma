"""Zero-price Dino Markets API connectivity probe for GitHub Actions."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.engine.data.dino_markets import DinoMarketsClient


def run_probe(api_key: str | None) -> dict[str, Any]:
    if not isinstance(api_key, str) or not api_key.strip():
        raise RuntimeError("DINO_API_KEY GitHub Actions secret eksik veya boş.")
    client = DinoMarketsClient(api_key, timeout=15, max_retries=0)
    try:
        books = client.list_books()
        leagues = client.list_leagues()
        if not any(row.get("key") == "iddaa_tr" for row in books):
            raise RuntimeError("Dino Markets /books kataloğunda iddaa_tr bulunamadı.")
        supported = sum(
            1 for row in leagues
            if row.get("kind") == "game"
            and row.get("sport") in {"soccer", "football", "basketball"}
        )
        game_leagues = sorted(
            (
                {
                    "league": row.get("league"),
                    "sport": row.get("sport"),
                    "name": row.get("name"),
                    "kind": row.get("kind"),
                    "country": row.get("country"),
                }
                for row in leagues
                if row.get("kind") == "game"
                and row.get("sport") in {"soccer", "football", "basketball"}
                and isinstance(row.get("league"), str)
                and isinstance(row.get("name"), str)
            ),
            key=lambda row: (
                str(row.get("sport") or ""),
                str(row.get("country") or ""),
                str(row.get("name") or ""),
                str(row.get("league") or ""),
            ),
        )
        return {
            "status": "SUCCEEDED",
            "iddaa_tr_available": "true",
            "catalog_book_count": len(books),
            "supported_game_league_count": supported,
            # Public catalogue metadata only; never include the API key or odds.
            "game_leagues": game_leagues,
        }
    finally:
        client.close()


def main() -> int:
    try:
        result = run_probe(os.getenv("DINO_API_KEY"))
        print("DINO_MARKETS_CONNECTIVITY " + json.dumps(result, sort_keys=True))
        print("No odds/prices were requested by this probe.")
        return 0
    except Exception as exc:
        print(
            "DINO_MARKETS_CONNECTIVITY_FAILED "
            + json.dumps(
                {"error_type": type(exc).__name__, "message": str(exc)[:240]},
                sort_keys=True,
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
