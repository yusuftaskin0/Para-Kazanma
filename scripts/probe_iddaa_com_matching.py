"""Read-only join probe: all current upcoming SportScore fixtures vs direct iddaa.com."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.engine.config import EngineConfig, PREDICTIONS_FILE
from scripts.engine.data.basketball import BasketballDataService
from scripts.engine.data.football import FootballDataService
from scripts.engine.data.iddaa_com import IddaaComClient, IddaaComOddsProvider
from scripts.sportscore_client import SportScoreClient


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
    max_queries: int = 12,
) -> dict:
    """Read-only exact-identity probe using unfiltered daily SportScore fixtures.

    The SportScore competition query parameter is not assumed to accept display
    names. Each sport/date is fetched once, then strict team, competition and
    kickoff checks are performed locally. Potential league aliases are reported
    for review only and are never applied automatically.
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
            stamp = event.get("d")
            if isinstance(stamp, bool) or not isinstance(stamp, (int, float)):
                continue
            try:
                kickoff = datetime.fromtimestamp(float(stamp), tz=timezone.utc)
            except (OverflowError, OSError, ValueError):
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

    ordered_groups = sorted(groups.items(), key=lambda item: (-len(item[1]), item[0]))
    query_count = returned_rows = 0
    exact_matches: list[dict] = []
    same_team_time_matches: list[dict] = []
    ambiguous_matches: list[dict] = []
    errors: list[dict] = []
    attempted_groups: list[dict] = []
    alias_evidence: dict[tuple[str, str], list[dict]] = {}

    for (sport, day), events in ordered_groups:
        if query_count >= max_queries:
            break
        query_count += 1
        group_report = {
            "sport": sport, "date": day,
            "unmatched_mbs_one_events": len(events),
            "query_mode": "unfiltered_daily_fixtures",
        }
        try:
            # Do not send competition display names as API filters: the provider
            # endpoint may require internal IDs/slugs and can silently return [].
            rows = sportscore.get_fixtures(
                sport=sport, match_date=day, status="upcoming", limit=100,
            )
        except Exception as exc:
            errors.append({
                "sport": sport, "date": day,
                "error": f"{type(exc).__name__}: {str(exc)[:160]}",
            })
            group_report["error"] = type(exc).__name__
            attempted_groups.append(group_report)
            continue

        returned_rows += len(rows)
        group_exact = group_team_time = group_ambiguous = 0
        for event in events:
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

            if len(candidates) > 1:
                group_ambiguous += 1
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
                "provider_match_id": (
                    row.get("id") or row.get("match_id") or row.get("matchId")
                ),
            }
            group_team_time += 1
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

        group_report.update({
            "rows_returned": len(rows),
            "possibly_truncated_at_provider_limit": len(rows) >= 100,
            "same_teams_and_kickoff_matches": group_team_time,
            "exact_competition_matches": sum(
                1 for item in exact_matches
                if item["sport"] == sport and item["kickoff"][:10] == day
            ),
            "ambiguous_team_and_kickoff_matches": group_ambiguous,
        })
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
        "enabled": True,
        "max_queries": max_queries,
        "queries_made": query_count,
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
                sportscore, iddaa, provider, saved_fixtures, now=now, max_queries=12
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
        fixtures_by_identity = {
            fixture.identity: fixture for fixture in [*football, *basketball]
        }
        fixtures = list(fixtures_by_identity.values())

        aliases = IddaaComOddsProvider.parse_league_map(config.iddaa_com_league_map_json)
        team_aliases = IddaaComOddsProvider.parse_team_map(config.iddaa_com_team_map_json)
        provider = IddaaComOddsProvider(iddaa, league_map=aliases, team_map=team_aliases)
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
        "upcoming_fixtures": len(fixtures),
        "fixtures_priced": len(snapshot.fixtures),
        "stats": stats,
        "sample_priced_fixtures": samples,
    }
    print("IDDAA_COM_MATCHING_PROBE " + json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
