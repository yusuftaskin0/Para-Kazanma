"""Read-only join probe: persisted upcoming SportScore fixtures vs direct iddaa.com."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.engine.config import PREDICTIONS_FILE
from scripts.engine.data.iddaa_com import IddaaComClient, IddaaComOddsProvider
from scripts.engine.schemas import Fixture
from scripts.engine.storage.predictions import PredictionStore


def main() -> int:
    now = datetime.now(timezone.utc)
    rows = PredictionStore(PREDICTIONS_FILE).list_records()
    fixtures, seen = [], set()
    for row in rows:
        try:
            kickoff = datetime.fromisoformat(str(row["kickoff"]).replace("Z", "+00:00"))
            if kickoff.tzinfo is None or kickoff.utcoffset() is None or kickoff.astimezone(timezone.utc) <= now:
                continue
            fixture = Fixture(
                sport=row["sport"], home_name=row["home_name"], away_name=row["away_name"],
                competition=row["competition"], kickoff=kickoff,
                provider=row["provider"], provider_match_id=row["provider_match_id"],
            )
        except (KeyError, TypeError, ValueError):
            continue
        if fixture.identity not in seen:
            seen.add(fixture.identity)
            fixtures.append(fixture)

    from scripts.engine.config import EngineConfig
    config = EngineConfig.from_env()
    aliases = IddaaComOddsProvider.parse_league_map(config.iddaa_com_league_map_json)
    team_aliases = IddaaComOddsProvider.parse_team_map(config.iddaa_com_team_map_json)
    client = IddaaComClient(timeout=config.api_timeout_seconds, max_retries=1)
    try:
        provider = IddaaComOddsProvider(client, league_map=aliases, team_map=team_aliases)
        snapshot, stats = provider.fetch_for_fixtures(fixtures, now=now)
    finally:
        client.close()

    fixture_by_identity = {f.identity: f for f in fixtures}
    samples = []
    for key, prices in list(snapshot.fixtures.items())[:20]:
        fixture = fixture_by_identity.get(f"{key[1]}:{key[0]}:{key[2]}")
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
        "upcoming_persisted_fixtures": len(fixtures),
        "fixtures_priced": len(snapshot.fixtures),
        "stats": stats,
        "sample_priced_fixtures": samples,
    }
    print("IDDAA_COM_MATCHING_PROBE " + json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
