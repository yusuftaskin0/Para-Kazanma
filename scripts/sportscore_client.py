
"""SportScore public API client.

Uses SportScore's public REST API.
The public widget endpoints do not require an API key.
"""

from __future__ import annotations

import logging
import os
import time
from typing import Any

import requests

logger = logging.getLogger(__name__)

BASE_URL = "https://sportscore.com"
SOURCE_NAME = "SportScore"
SOURCE_URL = "https://sportscore.com/"

HTTP_TIMEOUT = int(os.getenv("SPORTSCORE_TIMEOUT", "20"))
MAX_RETRIES = 3


class SportScoreError(Exception):
    """Raised when SportScore returns an unusable response."""


class SportScoreClient:
    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "QuantitativeRiskEngine/7.1",
        })

        # The public SportScore widget endpoints do not require
        # an API key. Never send secrets to undocumented endpoints.
        self.api_key_configured = bool(
            os.getenv("SPORTSCORE_API_KEY", "").strip()
        )

    def _get(self, endpoint: str, params: dict[str, Any]) -> dict:
        url = f"{BASE_URL}{endpoint}"

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = self.session.get(
                    url,
                    params=params,
                    timeout=HTTP_TIMEOUT,
                )

                if response.status_code == 429:
                    if attempt < MAX_RETRIES:
                        time.sleep(2 * attempt)
                        continue
                    raise SportScoreError("SportScore request limit reached.")

                response.raise_for_status()

                try:
                    data = response.json()
                except ValueError as exc:
                    raise SportScoreError(
                        "SportScore returned invalid JSON."
                    ) from exc

                if not isinstance(data, dict):
                    raise SportScoreError(
                        "Unexpected SportScore response format."
                    )

                return data

            except requests.RequestException as exc:
                if attempt == MAX_RETRIES:
                    raise SportScoreError(
                        f"SportScore connection failed: {exc}"
                    ) from exc

                time.sleep(attempt * 2)

        raise SportScoreError("SportScore request failed.")

    def get_matches(
        self,
        sport: str,
        limit: int = 50,
    ) -> list[dict]:
        """Fetch live and recent matches for football or basketball."""

        if sport not in {"football", "basketball"}:
            raise ValueError("Unsupported sport.")

        limit = max(1, min(int(limit), 50))

        data = self._get(
            "/api/widget/matches/",
            {
                "sport": sport,
                "limit": limit,
            },
        )

        matches = data.get("matches")

        if not isinstance(matches, list):
            raise SportScoreError(
                "Response does not contain a valid matches list."
            )

        return [
            match for match in matches
            if isinstance(match, dict)
        ]

    def get_match_detail(
        self,
        sport: str,
        match_id: str | None = None,
        slug: str | None = None,
    ) -> dict:
        """Fetch details for a single match."""

        if sport not in {"football", "basketball"}:
            raise ValueError("Unsupported sport.")

        if not match_id and not slug:
            raise ValueError("A match_id or slug is required.")

        params = {"sport": sport}

        if match_id:
            params["id"] = str(match_id)
        else:
            params["slug"] = str(slug)

        return self._get("/api/widget/match/", params)

    def get_team_schedule(
        self,
        sport: str,
        team_slug: str,
        limit: int = 10,
    ) -> dict:
        """Fetch a team's recent and upcoming fixtures."""

        if sport not in {"football", "basketball"}:
            raise ValueError("Unsupported sport.")

        if not team_slug:
            raise ValueError("team_slug is required.")

        return self._get(
            "/api/widget/team/",
            {
                "sport": sport,
                "slug": team_slug,
                "limit": max(1, min(int(limit), 30)),
            },
        )

    def get_standings(
        self,
        sport: str,
        competition_slug: str,
    ) -> dict:
        """Fetch competition standings."""

        if sport not in {"football", "basketball"}:
            raise ValueError("Unsupported sport.")

        if not competition_slug:
            raise ValueError("competition_slug is required.")

        return self._get(
            "/api/widget/standings/",
            {
                "sport": sport,
                "slug": competition_slug,
            },
        )

    def get_basketball_leaders(
        self,
        competition_slug: str = "nba",
        limit: int = 30,
    ) -> dict:
        """Fetch basketball player-stat leaders."""

        return self._get(
            "/api/widget/leaders/",
            {
                "sport": "basketball",
                "slug": competition_slug,
                "limit": max(1, min(int(limit), 30)),
            },
        )

    def get_basketball_team_leaders(
        self,
        competition_slug: str = "nba",
        limit: int = 40,
    ) -> dict:
        """Fetch basketball team-stat rankings."""

        return self._get(
            "/api/widget/team-leaders/",
            {
                "sport": "basketball",
                "slug": competition_slug,
                "limit": max(1, min(int(limit), 40)),
            },
        )

    def close(self) -> None:
        self.session.close()


def test_connection() -> dict:
    """Test both sports independently without hiding failures."""

    client = SportScoreClient()
    results = {}

    try:
        for sport in ("football", "basketball"):
            try:
                matches = client.get_matches(sport, limit=5)
                results[sport] = {
                    "success": True,
                    "matches_received": len(matches),
                    "sample": matches[:2],
                }
            except Exception as exc:
                logger.exception(
                    "SportScore %s test failed",
                    sport,
                )
                results[sport] = {
                    "success": False,
                    "error": str(exc),
                }

        results["source"] = SOURCE_NAME
        results["source_url"] = SOURCE_URL
        results["api_key_required_for_public_endpoint"] = False

        return results

    finally:
        client.close()
