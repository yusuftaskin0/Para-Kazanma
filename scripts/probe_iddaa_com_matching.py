"""Read-only join probe: all current upcoming SportScore fixtures vs direct iddaa.com."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.engine.config import EngineConfig, PREDICTIONS_FILE
from scripts.engine.data.basketball import BasketballDataService
from scripts.engine.data.football import FootballDataService
from scripts.engine.data.iddaa_com import IddaaComClient, IddaaComOddsProvider
from scripts.sportscore_client import SportScoreClient




def merge_exact_fixture_sets(*fixture_groups: list) -> list:
    """Combine exact provider fixtures while quarantining identity collisions."""
    merged: dict[str, Any] = {}
    for group in fixture_groups:
        for fixture in group:
            identity = getattr(fixture, "identity", None)
            if not isinstance(identity, str) or not identity.strip():
                raise RuntimeError("Fixture diagnostic row has no stable provider identity.")
            previous = merged.get(identity)
            if previous is None:
                merged[identity] = fixture
                continue
            fields = (
                "sport", "home_name", "away_name", "competition",
                "kickoff", "provider", "provider_match_id",
            )
            if any(getattr(previous, name, None) != getattr(fixture, name, None) for name in fields):
                raise RuntimeError(
                    f"Conflicting fixture payloads share provider identity {identity!r}."
                )
            # Repeated identical rows are safely counted once; the first source
            # remains authoritative and is never replaced by a later duplicate.
    return list(merged.values())


def load_saved_prediction_rows(path: Path = PREDICTIONS_FILE) -> list[dict]:
    """Load persisted prediction objects used to prime exact SportScore IDs.

    Only the SportScore client's exact event-tuple cache can reuse these IDs.
    Invalid records fail the diagnostic closed instead of silently weakening
    fixture identity checks.
    """
    source = Path(path)
    if not source.exists():
        return []
    try:
        lines = source.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise RuntimeError(f"Saved V8 predictions could not be read: {source}") from exc

    rows: list[dict] = []
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Invalid JSON in saved V8 predictions at line {line_number}."
            ) from exc
        if not isinstance(row, dict):
            raise RuntimeError(
                f"Saved V8 prediction at line {line_number} is not an object."
            )
        rows.append(row)
    return rows



def _raw_team_name(row: dict, side: str) -> str:
    value = row.get(side) or row.get(f"{side}_team") or row.get(f"{side}Team")
    if isinstance(value, dict):
        value = value.get("name") or value.get("title")
    return value.strip() if isinstance(value, str) else ""


def _raw_provider_id(row: dict) -> str | None:
    """Return only an ID field actually supplied by SportScore."""
    for key in ("id", "match_id", "matchId", "fixture_id", "fixtureId", "pk"):
        value = row.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return None


def _exact_team_search_slugs(
    payload: dict, expected_name: str, provider: IddaaComOddsProvider
) -> list[str]:
    """Use the production resolver; reject ambiguous exact-name results."""
    slug, ambiguous = provider._exact_team_search_slug(payload, expected_name)
    return [slug] if slug and not ambiguous else []


def _raw_competition_name(row: dict) -> str:
    value = row.get("competition") or row.get("league") or row.get("tournament")
    if isinstance(value, dict):
        value = value.get("name") or value.get("title")
    return value.strip() if isinstance(value, str) else ""


def _raw_kickoff(row: dict) -> datetime | None:
    value = row.get("time") or row.get("kickoff") or row.get("start_time") or row.get("date")
    try:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            stamp = float(value)
            if stamp > 10_000_000_000:
                stamp /= 1000
            return datetime.fromtimestamp(stamp, tz=timezone.utc)
        if isinstance(value, str):
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return parsed.astimezone(timezone.utc) if parsed.tzinfo else None
    except (OverflowError, OSError, TypeError, ValueError):
        return None
    return None


def _competition_slug(value: str) -> str:
    import re
    import unicodedata
    ascii_value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_value.casefold()).strip("-")


def probe_targeted_competition_fixtures(
    sportscore: SportScoreClient,
    iddaa: IddaaComClient,
    provider: IddaaComOddsProvider,
    fixtures: list,
    *,
    now: datetime,
    max_queries: int = 40,
) -> dict:
    """Read-only exact-identity probe with daily and team-scoped fixture queries.

    SportScore's competition display-name filter returned empty results in the
    previous live probe. This version uses unfiltered daily fixtures first, then
    the provider's team filter for events omitted by the 100-row daily cap.
    Every match is still checked locally against exact teams, competition and
    kickoff. Alias candidates are diagnostic only and never auto-applied.
    """
    competitions = iddaa.list_competitions()
    comp_by_id = {
        str(row.get("i")): row for row in competitions
        if isinstance(row, dict) and row.get("i") is not None
    }
    groups: dict[tuple[str, str], list[dict]] = {}
    for sport_id, sport in ((1, "football"), (2, "basketball")):
        for event in iddaa.get_events(sport_id):
            if event.get("mbc") != 1 or isinstance(event.get("mbc"), bool):
                continue
            kickoff = provider._event_kickoff(event.get("d"))
            if kickoff is None:
                continue
            if kickoff <= now:
                continue
            competition = comp_by_id.get(str(event.get("ci")))
            comp_name = competition.get("n") if isinstance(competition, dict) else None
            if not isinstance(comp_name, str) or not comp_name.strip():
                continue
            home, _ = provider._normalize_team(event.get("hn"), comp_name)
            away, _ = provider._normalize_team(event.get("an"), comp_name)
            matched = any(
                fixture.sport == sport
                and provider._normalize(fixture.home_name) == home
                and provider._normalize(fixture.away_name) == away
                and provider._normalize(provider.league_map.get(fixture.competition, fixture.competition))
                == provider._normalize(comp_name)
                and abs((fixture.kickoff.astimezone(timezone.utc) - kickoff).total_seconds())
                <= provider.KICKOFF_TOLERANCE.total_seconds()
                for fixture in fixtures
            )
            if matched:
                continue
            key = (sport, kickoff.date().isoformat())
            groups.setdefault(key, []).append({
                "event_id": str(event.get("i")),
                "home": str(event.get("hn") or ""),
                "away": str(event.get("an") or ""),
                "competition": comp_name.strip(),
                "kickoff": kickoff,
                "home_normalized": home,
                "away_normalized": away,
            })

    def matching_candidates(event: dict, rows: list[dict]) -> list[tuple[dict, str, datetime]]:
        candidates = []
        for row in rows:
            home = provider._normalize(_raw_team_name(row, "home"))
            away = provider._normalize(_raw_team_name(row, "away"))
            competition_name = _raw_competition_name(row)
            kickoff = _raw_kickoff(row)
            if (
                home == event["home_normalized"]
                and away == event["away_normalized"]
                and kickoff is not None
                and abs((kickoff - event["kickoff"]).total_seconds())
                <= provider.KICKOFF_TOLERANCE.total_seconds()
            ):
                candidates.append((row, competition_name, kickoff))
        return candidates

    query_count = returned_rows = 0
    exact_matches: list[dict] = []
    same_team_time_matches: list[dict] = []
    ambiguous_matches: list[dict] = []
    errors: list[dict] = []
    attempted_groups: list[dict] = []
    alias_evidence: dict[tuple[str, str], list[dict]] = {}

    for (sport, day), events in sorted(groups.items(), key=lambda item: (-len(item[1]), item[0])):
        if query_count >= max_queries:
            break
        group_report = {
            "sport": sport, "date": day,
            "unmatched_mbs_one_events": len(events),
            "daily_query": None, "team_queries": [], "search_queries": [],
        }
        daily_rows: list[dict] = []
        query_count += 1
        try:
            daily_rows = sportscore.get_fixtures(
                sport=sport, match_date=day, status="upcoming", limit=100,
            )
            returned_rows += len(daily_rows)
            group_report["daily_query"] = {
                "rows_returned": len(daily_rows),
                "possibly_truncated_at_provider_limit": len(daily_rows) >= 100,
            }
        except Exception as exc:
            errors.append({
                "sport": sport, "date": day, "query_mode": "daily",
                "error": f"{type(exc).__name__}: {str(exc)[:160]}",
            })
            group_report["daily_query"] = {"error": type(exc).__name__}

        for event in events:
            candidates = matching_candidates(event, daily_rows)
            query_variants: list[str] = []
            if not candidates:
                # The SportScore fixtures API documents team as a slug.
                guessed_slug = _competition_slug(event["home"])
                if guessed_slug:
                    query_variants.append(guessed_slug)
                for team_query in query_variants:
                    if query_count >= max_queries:
                        break
                    query_count += 1
                    try:
                        team_rows = sportscore.get_fixtures(
                            sport=sport, match_date=day, status="upcoming",
                            team=team_query, limit=100,
                        )
                        returned_rows += len(team_rows)
                        team_candidates = matching_candidates(event, team_rows)
                        group_report["team_queries"].append({
                            "event_id": event["event_id"],
                            "team_query": team_query,
                            "rows_returned": len(team_rows),
                            "exact_team_kickoff_candidates": len(team_candidates),
                        })
                        if team_candidates:
                            candidates = team_candidates
                            break
                    except Exception as exc:
                        errors.append({
                            "sport": sport, "date": day, "event_id": event["event_id"],
                            "team_query": team_query,
                            "error": f"{type(exc).__name__}: {str(exc)[:160]}",
                        })
                        group_report["team_queries"].append({
                            "event_id": event["event_id"],
                            "team_query": team_query,
                            "error": type(exc).__name__,
                        })

            if not candidates:
                # Resolve canonical slugs through SportScore search. A returned
                # result is used only when its team display name exactly matches
                # the iddaa.com name; fuzzy search hits are never accepted.
                for team_name in (event["home"], event["away"]):
                    if query_count >= max_queries:
                        break
                    query_count += 1
                    try:
                        search_payload = sportscore.search(team_name, sport=sport, limit=30)
                        slugs = _exact_team_search_slugs(search_payload, team_name, provider)
                        group_report["search_queries"].append({
                            "event_id": event["event_id"], "query": team_name,
                            "exact_name_team_slugs": slugs[:5],
                        })
                    except Exception as exc:
                        errors.append({
                            "sport": sport, "date": day, "event_id": event["event_id"],
                            "search_query": team_name,
                            "error": f"{type(exc).__name__}: {str(exc)[:160]}",
                        })
                        group_report["search_queries"].append({
                            "event_id": event["event_id"], "query": team_name,
                            "error": type(exc).__name__,
                        })
                        continue

                    for canonical_slug in slugs[:2]:
                        if query_count >= max_queries:
                            break
                        query_count += 1
                        try:
                            team_rows = sportscore.get_fixtures(
                                sport=sport, match_date=day, status="upcoming",
                                team=canonical_slug, limit=100,
                            )
                            returned_rows += len(team_rows)
                            team_candidates = matching_candidates(event, team_rows)
                            group_report["team_queries"].append({
                                "event_id": event["event_id"],
                                "team_query": canonical_slug,
                                "query_source": "exact_name_search",
                                "rows_returned": len(team_rows),
                                "exact_team_kickoff_candidates": len(team_candidates),
                            })
                            if team_candidates:
                                candidates = team_candidates
                                break
                        except Exception as exc:
                            errors.append({
                                "sport": sport, "date": day, "event_id": event["event_id"],
                                "team_query": canonical_slug,
                                "error": f"{type(exc).__name__}: {str(exc)[:160]}",
                            })
                    if candidates:
                        break

            if len(candidates) > 1:
                ambiguous_matches.append({
                    "event_id": event["event_id"], "sport": sport,
                    "home": event["home"], "away": event["away"],
                    "iddaa_competition": event["competition"],
                    "kickoff": event["kickoff"].isoformat(),
                    "candidate_provider_competitions": sorted({
                        comp for _, comp, _ in candidates if comp
                    }),
                })
                continue
            if not candidates:
                continue

            row, provider_competition, provider_kickoff = candidates[0]
            candidate = {
                "event_id": event["event_id"], "sport": sport,
                "home": event["home"], "away": event["away"],
                "iddaa_competition": event["competition"],
                "provider_home": _raw_team_name(row, "home"),
                "provider_away": _raw_team_name(row, "away"),
                "provider_competition": provider_competition,
                "kickoff": event["kickoff"].isoformat(),
                "provider_kickoff": provider_kickoff.isoformat(),
                "provider_match_id": _raw_provider_id(row),
                "provider_row_keys": sorted(str(key) for key in row.keys())[:50],
                "provider_identity_fields": {
                    key: row.get(key) for key in ("id", "match_id", "matchId", "fixture_id", "fixtureId", "pk")
                    if row.get(key) is not None
                },
            }
            same_team_time_matches.append(candidate)
            mapped_competition = provider.league_map.get(
                provider_competition, provider_competition
            )
            if provider._normalize(mapped_competition) == provider._normalize(event["competition"]):
                exact_matches.append(candidate)
            elif provider_competition:
                alias_evidence.setdefault(
                    (provider_competition, event["competition"]), []
                ).append(candidate)

        group_report["exact_event_matches"] = sum(
            1 for item in exact_matches
            if item["sport"] == sport and item["kickoff"][:10] == day
        )
        group_report["same_teams_and_kickoff_matches"] = sum(
            1 for item in same_team_time_matches
            if item["sport"] == sport and item["kickoff"][:10] == day
        )
        group_report["ambiguous_team_and_kickoff_matches"] = sum(
            1 for item in ambiguous_matches
            if item["sport"] == sport and item["kickoff"][:10] == day
        )
        attempted_groups.append(group_report)

    alias_candidates = []
    for (provider_competition, iddaa_competition), evidence in sorted(alias_evidence.items()):
        alias_candidates.append({
            "sportscore_competition": provider_competition,
            "iddaa_competition": iddaa_competition,
            "supporting_exact_team_kickoff_pairs": len(evidence),
            "event_ids": [item["event_id"] for item in evidence[:10]],
            "review_status": (
                "multiple_exact_event_pairs_review_required"
                if len(evidence) >= 2 else "single_exact_event_pair_review_required"
            ),
            "auto_applied": False,
        })

    return {
        "enabled": True, "max_queries": max_queries, "queries_made": query_count,
        "fixture_rows_returned": returned_rows,
        "unmatched_mbs_one_groups": len(groups),
        "groups_attempted": attempted_groups,
        "exact_event_matches": exact_matches,
        "same_teams_and_kickoff_matches": same_team_time_matches,
        "competition_alias_candidates": alias_candidates,
        "ambiguous_matches": ambiguous_matches,
        "query_errors": errors,
        "note": (
            "Diagnostic only. Alias candidates are not applied automatically; "
            "production joins still require exact team, competition and kickoff identity."
        ),
    }

def main() -> int:
    now = datetime.now(timezone.utc)
    config = EngineConfig.from_env()

    if "--targeted" in sys.argv[1:]:
        saved_predictions = load_saved_prediction_rows()
        saved_fixtures = []
        for row in saved_predictions:
            sport = row.get("sport")
            home = row.get("home_name") or row.get("home")
            away = row.get("away_name") or row.get("away")
            competition = row.get("competition")
            try:
                kickoff = datetime.fromisoformat(
                    str(row.get("kickoff")).replace("Z", "+00:00")
                )
            except (TypeError, ValueError):
                continue
            if (
                sport not in {"football", "basketball"}
                or not isinstance(home, str) or not home.strip()
                or not isinstance(away, str) or not away.strip()
                or not isinstance(competition, str) or not competition.strip()
                or kickoff.tzinfo is None or kickoff.utcoffset() is None
                or kickoff.astimezone(timezone.utc) <= now
            ):
                continue
            saved_fixtures.append(SimpleNamespace(
                sport=sport, home_name=home, away_name=away,
                competition=competition, kickoff=kickoff,
            ))

        sportscore = SportScoreClient(
            timeout=config.api_timeout_seconds,
            max_retries=1,
            min_request_interval=1.25,
        )
        iddaa = IddaaComClient(timeout=config.api_timeout_seconds, max_retries=1)
        try:
            aliases = IddaaComOddsProvider.parse_league_map(config.iddaa_com_league_map_json)
            team_aliases = IddaaComOddsProvider.parse_team_map(config.iddaa_com_team_map_json)
            provider = IddaaComOddsProvider(iddaa, league_map=aliases, team_map=team_aliases)
            targeted = probe_targeted_competition_fixtures(
                sportscore, iddaa, provider, saved_fixtures, now=now, max_queries=100
            )
        finally:
            iddaa.close()
            sportscore.close()

        report = {
            "status": "SUCCEEDED",
            "captured_at": now.isoformat(),
            "saved_prediction_rows": len(saved_predictions),
            "saved_upcoming_fixture_rows": len(saved_fixtures),
            "targeted_competition_probe": targeted,
        }
        Path("reports").mkdir(parents=True, exist_ok=True)
        Path("reports/iddaa_targeted_fixture_probe.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print("IDDAA_COM_MATCHING_PROBE " + json.dumps(report, ensure_ascii=False, sort_keys=True))
        return 0

    end_date = (now + timedelta(days=7)).date()
    sportscore = SportScoreClient(
        timeout=config.api_timeout_seconds,
        max_retries=1,
        min_request_interval=1.25,
    )
    iddaa = IddaaComClient(timeout=config.api_timeout_seconds, max_retries=1)
    try:
        saved_predictions = load_saved_prediction_rows()
        cached_ids, ambiguous_saved_events = sportscore.set_known_fixture_identities(
            saved_predictions
        )
        print(
            "[IDDAA_PROBE_IDENTITY_CACHE] "
            + json.dumps(
                {
                    "saved_prediction_rows": len(saved_predictions),
                    "exact_provider_ids_cached": cached_ids,
                    "ambiguous_saved_events_quarantined": ambiguous_saved_events,
                },
                ensure_ascii=False,
                sort_keys=True,
            ),
            flush=True,
        )

        football = FootballDataService(sportscore).upcoming(
            now.date(), end_date, limit_per_day=100
        )
        basketball = BasketballDataService(sportscore).upcoming(
            now.date(), end_date, limit_per_day=100
        )
        sportscore_fixtures = merge_exact_fixture_sets(football, basketball)

        aliases = IddaaComOddsProvider.parse_league_map(config.iddaa_com_league_map_json)
        team_aliases = IddaaComOddsProvider.parse_team_map(config.iddaa_com_team_map_json)
        provider = IddaaComOddsProvider(iddaa, league_map=aliases, team_map=team_aliases)
        supplemental_fixtures, supplemental_stats = provider.discover_mbs_one_fixtures(
            sportscore,
            sportscore_fixtures,
            now=now,
            start_date=now.date(),
            end_date=end_date,
            max_searches=350,
            max_supplemental_fixtures=100,
        )
        fixtures = merge_exact_fixture_sets(sportscore_fixtures, supplemental_fixtures)
        fixtures_by_identity = {fixture.identity: fixture for fixture in fixtures}
        snapshot, stats = provider.fetch_for_fixtures(fixtures, now=now)

    finally:
        iddaa.close()
        sportscore.close()

    samples = []
    for key, prices in list(snapshot.fixtures.items())[:20]:
        fixture = fixtures_by_identity.get(f"{key[1]}:{key[0]}:{key[2]}")
        samples.append({
            "sport": key[0],
            "home": fixture.home_name if fixture else None,
            "away": fixture.away_name if fixture else None,
            "competition": fixture.competition if fixture else None,
            "markets": sorted(prices),
        })

    report = {
        "status": "SUCCEEDED",
        "captured_at": snapshot.captured_at.isoformat(),
        "source": snapshot.source,
        "parity_verified": snapshot.parity_verified,
        "fixture_window": {
            "start": now.date().isoformat(),
            "end": end_date.isoformat(),
            "source": "live SportScore upcoming fixtures",
        },
        "saved_prediction_rows": len(saved_predictions),
        "exact_provider_ids_cached": cached_ids,
        "ambiguous_saved_events_quarantined": ambiguous_saved_events,
        "football_fixtures": len(football),
        "basketball_fixtures": len(basketball),
        "sportscore_fixtures": len(sportscore_fixtures),
        "supplemental_iddaa_fixtures": len(supplemental_fixtures),
        "supplemental_discovery": supplemental_stats,
        "upcoming_fixtures": len(fixtures),
        "fixtures_priced": len(snapshot.fixtures),
        "stats": stats,
        "sample_priced_fixtures": samples,
    }
    print("IDDAA_COM_MATCHING_PROBE " + json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
