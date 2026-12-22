"""Read-only join probe: all current upcoming SportScore fixtures vs direct iddaa.com."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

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


def main() -> int:
    now = datetime.now(timezone.utc)
    config = EngineConfig.from_env()
    end_date = (now + timedelta(days=7)).date()

    sportscore = SportScoreClient(
        timeout=config.api_timeout_seconds,
        max_retries=1,
        min_request_interval=1.25,
    )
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
    finally:
        sportscore.close()

    fixtures_by_identity = {
        fixture.identity: fixture for fixture in [*football, *basketball]
    }
    fixtures = list(fixtures_by_identity.values())

    aliases = IddaaComOddsProvider.parse_league_map(config.iddaa_com_league_map_json)
    team_aliases = IddaaComOddsProvider.parse_team_map(config.iddaa_com_team_map_json)
    iddaa = IddaaComClient(timeout=config.api_timeout_seconds, max_retries=1)
    try:
        provider = IddaaComOddsProvider(iddaa, league_map=aliases, team_map=team_aliases)
        snapshot, stats = provider.fetch_for_fixtures(fixtures, now=now)
    finally:
        iddaa.close()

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
