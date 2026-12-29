"""Read-only shadow comparison of direct iddaa.com prices vs Dino iddaa_tr.

This probe NEVER authorizes third-party prices for predictions. Official MBS=1
events and direct iddaa.com event-detail prices are the sole comparison anchor.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
import sys
import unicodedata
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.engine.data.dino_markets import DinoIddaaOddsProvider, DinoMarketsClient
from scripts.engine.data.iddaa_com import IddaaComClient, IddaaComOddsProvider
from scripts.engine.schemas import Fixture


def _normalize(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def _write_report(path: str | Path, report: Mapping[str, Any]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    temporary.replace(target)


def run_probe(
    iddaa_client: Any,
    dino_client: Any,
    *,
    now: datetime | None = None,
    report_path: str | Path = "reports/iddaa_dino_parity_latest.json",
    dino_league_map_raw: str | None = None,
) -> dict[str, Any]:
    """Compare a strict sample of iddaa.com MBS=1 event prices against iddaa_tr."""
    reference = now or datetime.now(timezone.utc)
    if not isinstance(reference, datetime) or reference.tzinfo is None or reference.utcoffset() is None:
        raise ValueError("Probe zamanı saat dilimli datetime olmalıdır.")
    reference = reference.astimezone(timezone.utc)

    stats: dict[str, Any] = {
        "status": "SUCCEEDED",
        "generated_at": reference.isoformat(),
        "scope": "shadow_provider_diagnostic_only",
        "official_source": "iddaa.com:sportsbookv2",
        "primary_source": "iddaa.com:sportsbookv2",
        "comparison_source": "dino.markets:iddaa_tr",
        "shadow_prices_authorized_for_ev": False,
        "note": (
            "This report evaluates only the Dino iddaa_tr shadow feed. "
            "It does not authorize, revoke, or replace direct iddaa.com prices."
        ),
        "official_events_seen": 0,
        "official_upcoming_events": 0,
        "official_mbs_one_events": 0,
        "official_details_verified": 0,
        "official_details_rejected": 0,
        "official_events_with_usable_prices": 0,
        "fixtures_sent_to_shadow_provider": 0,
        "shadow_events_matched": 0,
        "shadow_events_without_match": 0,
        "fixtures_with_comparable_prices": 0,
        "market_pairs_compared": 0,
        "exact_price_matches": 0,
        "mismatched_price_pairs": 0,
        "official_markets_missing_from_shadow": 0,
        "events_with_full_exact_market_parity": 0,
        "events_with_any_price_mismatch": 0,
        "unmapped_dino_competitions": [],
        "mismatch_samples": [],
        "unmatched_samples": [],
        # This probe is diagnostic only: never enable the odds adapter from it.
        "parity_verified": False,
        "prices_authorized_for_ev": False,
    }

    competitions = iddaa_client.list_competitions()
    competition_by_id = {
        str(row.get("i")): row
        for row in competitions
        if isinstance(row, Mapping) and row.get("i") is not None
    }

    fixtures: list[Fixture] = []
    official_prices: dict[str, dict[str, float]] = {}
    seen_event_ids: set[tuple[int, str]] = set()

    for sport_id in (1, 2):
        events = iddaa_client.get_events(sport_id)
        stats["official_events_seen"] += len(events)
        sport = "football" if sport_id == 1 else "basketball"
        for event in events:
            if not isinstance(event, Mapping):
                continue
            kickoff = IddaaComOddsProvider._event_kickoff(event.get("d"))
            if kickoff is None or kickoff <= reference:
                continue
            stats["official_upcoming_events"] += 1
            mbs = event.get("mbc")
            if isinstance(mbs, bool) or not isinstance(mbs, int) or mbs != 1:
                continue
            stats["official_mbs_one_events"] += 1

            raw_event_id = event.get("i")
            if isinstance(raw_event_id, bool) or not isinstance(raw_event_id, (int, str)):
                stats["official_details_rejected"] += 1
                continue
            event_id = str(raw_event_id).strip()
            if not event_id or (sport_id, event_id) in seen_event_ids:
                stats["official_details_rejected"] += 1
                continue
            seen_event_ids.add((sport_id, event_id))

            competition = competition_by_id.get(str(event.get("ci")))
            if not isinstance(competition, Mapping) or str(competition.get("si")) != str(sport_id):
                stats["official_details_rejected"] += 1
                continue
            home, away, competition_name = event.get("hn"), event.get("an"), competition.get("n")
            if not all(isinstance(x, str) and x.strip() for x in (home, away, competition_name)):
                stats["official_details_rejected"] += 1
                continue

            fixture = Fixture(
                sport=sport,
                home_name=home.strip(),
                away_name=away.strip(),
                competition=competition_name.strip(),
                kickoff=kickoff,
                provider="iddaa.com",
                provider_match_id=event_id,
                source_payload={"official_mbs": 1, "official_event_id": event_id},
            )
            try:
                detail = iddaa_client.get_event_details(event_id)
            except Exception:
                stats["official_details_rejected"] += 1
                continue
            if not isinstance(detail, Mapping):
                stats["official_details_rejected"] += 1
                continue

            detail_id = detail.get("i", detail.get("id"))
            if detail_id is None or str(detail_id).strip() != event_id:
                stats["official_details_rejected"] += 1
                continue
            detail_mbs = detail.get("mbc")
            if detail_mbs is not None and (
                isinstance(detail_mbs, bool)
                or not isinstance(detail_mbs, int)
                or detail_mbs != 1
            ):
                stats["official_details_rejected"] += 1
                continue
            identity_mismatch = False
            for field, expected in (("hn", home), ("an", away)):
                actual = detail.get(field)
                if actual is not None and _normalize(actual) != _normalize(expected):
                    identity_mismatch = True
            detail_competition = detail.get("ci")
            if detail_competition is not None and str(detail_competition) != str(event.get("ci")):
                identity_mismatch = True
            detail_time = detail.get("d")
            if detail_time is not None:
                parsed_detail_time = IddaaComOddsProvider._event_kickoff(detail_time)
                if parsed_detail_time is None or abs((parsed_detail_time - kickoff).total_seconds()) > 60:
                    identity_mismatch = True
            markets = detail.get("m")
            if identity_mismatch or not isinstance(markets, list):
                stats["official_details_rejected"] += 1
                continue

            stats["official_details_verified"] += 1
            prices = IddaaComOddsProvider._market_prices(fixture, {"m": markets})
            if not prices:
                continue
            official_prices[fixture.identity] = prices
            fixtures.append(fixture)
            stats["official_events_with_usable_prices"] += 1

    stats["fixtures_sent_to_shadow_provider"] = len(fixtures)
    if not fixtures:
        stats["status"] = "NO_OFFICIAL_MBS_ONE_PRICED_EVENTS"
        stats["unmapped_dino_competitions"] = []
        _write_report(report_path, stats)
        return stats

    books = dino_client.list_books()
    if not any(isinstance(row, Mapping) and row.get("key") == "iddaa_tr" for row in books):
        raise RuntimeError("Dino Markets kitap kataloğunda iddaa_tr bulunamadı.")
    dino_leagues = dino_client.list_leagues()

    league_map = DinoIddaaOddsProvider.parse_league_map(dino_league_map_raw)
    for fixture in fixtures:
        accepted_names = DinoIddaaOddsProvider._league_name_candidates(fixture)
        candidates = [
            row for row in dino_leagues
            if isinstance(row, Mapping)
            and _normalize(row.get("name")) in accepted_names
            and (
                (fixture.sport == "football" and str(row.get("sport") or "").casefold() in {"football", "soccer"})
                or (fixture.sport == "basketball" and str(row.get("sport") or "").casefold() == "basketball")
            )
            and row.get("kind", "game") == "game"
        ]
        codes = {
            row.get("league") for row in candidates
            if isinstance(row.get("league"), str) and row.get("league").strip()
        }
        if len(codes) == 1:
            league_map.setdefault(f"{fixture.sport}:{fixture.competition}", next(iter(codes)))
        elif not codes:
            label = f"{fixture.sport}:{fixture.competition}"
            if label not in stats["unmapped_dino_competitions"]:
                stats["unmapped_dino_competitions"].append(label)

    class _CatalogCachedDinoClient:
        def list_books(self):
            return books

        def list_leagues(self):
            return dino_leagues

        def get_odds(self, *args, **kwargs):
            return dino_client.get_odds(*args, **kwargs)

    provider = DinoIddaaOddsProvider(
        _CatalogCachedDinoClient(),
        max_odds_events=300,
        max_league_queries=100,
        max_pages_per_league=3,
        league_map=league_map,
        parity_verified=False,
        clock=lambda: reference,
    )
    shadow_snapshot, shadow_stats = provider.fetch_for_fixtures(fixtures, now=reference)
    stats["shadow_provider"] = shadow_stats
    stats["unmapped_dino_competitions"] = sorted(set(stats["unmapped_dino_competitions"]))

    for fixture in fixtures:
        official = official_prices[fixture.identity]
        shadow = shadow_snapshot.lookup(fixture)
        if not shadow:
            stats["shadow_events_without_match"] += 1
            if len(stats["unmatched_samples"]) < 20:
                stats["unmatched_samples"].append({
                    "sport": fixture.sport,
                    "competition": fixture.competition,
                    "home": fixture.home_name,
                    "away": fixture.away_name,
                    "kickoff_utc": fixture.kickoff.isoformat(),
                    "official_market_keys": sorted(official),
                })
            continue

        stats["shadow_events_matched"] += 1
        common = sorted(set(official) & set(shadow))
        missing = sorted(set(official) - set(shadow))
        stats["official_markets_missing_from_shadow"] += len(missing)
        if common:
            stats["fixtures_with_comparable_prices"] += 1
        event_mismatch = False
        for market in common:
            stats["market_pairs_compared"] += 1
            official_price = official[market]
            shadow_price = shadow[market]
            if math.isclose(official_price, shadow_price, rel_tol=0.0, abs_tol=1e-9):
                stats["exact_price_matches"] += 1
            else:
                event_mismatch = True
                stats["mismatched_price_pairs"] += 1
                if len(stats["mismatch_samples"]) < 20:
                    stats["mismatch_samples"].append({
                        "sport": fixture.sport,
                        "competition": fixture.competition,
                        "home": fixture.home_name,
                        "away": fixture.away_name,
                        "market": market,
                        "official_price": official_price,
                        "shadow_price": shadow_price,
                    })
        if event_mismatch:
            stats["events_with_any_price_mismatch"] += 1
        elif common and not missing:
            stats["events_with_full_exact_market_parity"] += 1

    total_pairs = stats["market_pairs_compared"]
    stats["exact_market_price_rate"] = (
        stats["exact_price_matches"] / total_pairs if total_pairs else None
    )
    stats["event_full_parity_rate"] = (
        stats["events_with_full_exact_market_parity"] / stats["shadow_events_matched"]
        if stats["shadow_events_matched"] else None
    )
    stats["shadow_snapshot_source"] = shadow_snapshot.source
    stats["shadow_snapshot_parity_verified"] = shadow_snapshot.parity_verified
    # Hard-coded fail-closed: an audit result cannot promote a betting feed.
    stats["parity_verified"] = False
    stats["prices_authorized_for_ev"] = False
    _write_report(report_path, stats)
    return stats


def main() -> int:
    api_key = os.getenv("DINO_API_KEY")
    if not isinstance(api_key, str) or not api_key.strip():
        report = {
            "status": "SKIPPED_MISSING_DINO_API_KEY",
            "scope": "shadow_provider_diagnostic_only",
            "official_source": "iddaa.com:sportsbookv2",
            "primary_source": "iddaa.com:sportsbookv2",
            "comparison_source": "dino.markets:iddaa_tr",
            "note": "This report does not authorize, revoke, or replace direct iddaa.com prices.",
            "parity_verified": False,
            "prices_authorized_for_ev": False,
            "shadow_prices_authorized_for_ev": False,
        }
        _write_report("reports/iddaa_dino_parity_latest.json", report)
        print("IDDAA_DINO_PARITY_AUDIT " + json.dumps(report, sort_keys=True))
        return 0

    iddaa_client = IddaaComClient(timeout=20, max_retries=1)
    dino_client = DinoMarketsClient(api_key, timeout=20, max_retries=1)
    try:
        report = run_probe(
            iddaa_client,
            dino_client,
            dino_league_map_raw=os.getenv("DINO_LEAGUE_MAP_JSON"),
        )
        summary = {
            key: report.get(key)
            for key in (
                "status", "scope", "official_source", "primary_source", "comparison_source",
                "shadow_prices_authorized_for_ev", "official_mbs_one_events", "official_details_verified",
                "official_events_with_usable_prices", "fixtures_sent_to_shadow_provider",
                "shadow_events_matched", "shadow_events_without_match",
                "market_pairs_compared", "exact_price_matches",
                "mismatched_price_pairs", "official_markets_missing_from_shadow",
                "event_full_parity_rate", "parity_verified", "prices_authorized_for_ev",
            )
        }
        print("IDDAA_DINO_PARITY_AUDIT " + json.dumps(summary, ensure_ascii=False, sort_keys=True))
        return 0
    except Exception as exc:
        report = {
            "status": "FAILED",
            "scope": "shadow_provider_diagnostic_only",
            "official_source": "iddaa.com:sportsbookv2",
            "primary_source": "iddaa.com:sportsbookv2",
            "comparison_source": "dino.markets:iddaa_tr",
            "note": "This report does not authorize, revoke, or replace direct iddaa.com prices.",
            "error_type": type(exc).__name__,
            "error": str(exc)[:240],
            "parity_verified": False,
            "prices_authorized_for_ev": False,
            "shadow_prices_authorized_for_ev": False,
        }
        _write_report("reports/iddaa_dino_parity_latest.json", report)
        print("IDDAA_DINO_PARITY_AUDIT " + json.dumps(report, ensure_ascii=False, sort_keys=True))
        return 2
    finally:
        iddaa_client.close()
        dino_client.close()


if __name__ == "__main__":
    raise SystemExit(main())
