import requests
from typing import Any, Dict, List, Optional


class SportScoreError(Exception):
    """SportScore API hataları."""


class SportScoreClient:
    BASE_URL = "https://sportscore.com/api/widget"

    def __init__(self, timeout: int = 20):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "QuantitativeRiskEngine/7.1"
        })

    def _get(self, endpoint: str, params: Dict[str, Any]) -> Any:
        url = f"{self.BASE_URL}/{endpoint}/"

        try:
            response = self.session.get(
                url,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()

            try:
                return response.json()
            except ValueError as exc:
                raise SportScoreError(
                    f"API geçerli JSON döndürmedi: {url}"
                ) from exc

        except requests.RequestException as exc:
            raise SportScoreError(
                f"SportScore bağlantı hatası: {exc}"
            ) from exc

    def get_matches(
        self,
        sport: str = "football",
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        sport = sport.lower().strip()

        if sport not in ("football", "basketball"):
            raise ValueError("Desteklenmeyen spor.")

        if not 1 <= limit <= 50:
            raise ValueError("limit 1 ile 50 arasında olmalı.")

        data = self._get(
            "matches",
            {"sport": sport, "limit": limit}
        )

        if isinstance(data, list):
            return data

        if isinstance(data, dict):
            matches = data.get("matches")
            if isinstance(matches, list):
                return matches

        raise SportScoreError(
            "Maç listesi yanıtında matches listesi bulunamadı."
        )

    def get_team_matches(
        self,
        sport: str,
        slug: str,
        limit: int = 20
    ) -> Any:
        sport = sport.strip().lower()
        slug = slug.strip()

        if sport not in ("football", "basketball"):
            raise ValueError("Desteklenmeyen spor.")

        if not slug:
            raise ValueError("Takım slug boş olamaz.")

        if not 1 <= limit <= 50:
            raise ValueError("limit 1 ile 50 arasında olmalı.")

        return self._get(
            "team",
            {
                "sport": sport,
                "slug": slug,
                "limit": limit
            }
        )

    def get_match_details(
        self,
        sport: str,
        match_id: Optional[str] = None,
        slug: Optional[str] = None
    ) -> Any:
        sport = sport.strip().lower()

        if sport not in ("football", "basketball"):
            raise ValueError("Desteklenmeyen spor.")

        if bool(match_id) == bool(slug):
            raise ValueError(
                "Yalnızca match_id veya slug verilmelidir."
            )

        params = {"sport": sport}

        if match_id:
            params["id"] = match_id
        else:
            params["slug"] = slug

        return self._get("match", params)

    def get_basketball_leaders(
        self,
        competition_slug: str = "nba",
        limit: int = 30
    ) -> Any:
        if not competition_slug.strip():
            raise ValueError("competition_slug boş olamaz.")

        if not 1 <= limit <= 30:
            raise ValueError("limit 1 ile 30 arasında olmalı.")

        return self._get(
            "leaders",
            {
                "sport": "basketball",
                "slug": competition_slug,
                "limit": limit
            }
        )

    def close(self):
        self.session.close()
