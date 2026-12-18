
import requests
from typing import Any, Dict, List, Optional


class SportScoreError(Exception):
    """SportScore API hataları."""


class SportScoreClient:
    BASE_URL = "https://sportscore.com/api/widget"

    SUPPORTED_SPORTS = ("football", "basketball")

    def __init__(self, timeout: int = 20):
        if timeout <= 0:
            raise ValueError("timeout pozitif bir sayı olmalı.")

        self.timeout = timeout
        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "QuantitativeRiskEngine/7.1"
        })

    def _validate_sport(self, sport: str) -> str:
        if not isinstance(sport, str):
            raise ValueError("sport metin olmalı.")

        sport = sport.strip().lower()

        if sport not in self.SUPPORTED_SPORTS:
            raise ValueError("Desteklenmeyen spor.")

        return sport

    def _get(
        self,
        endpoint: str,
        params: Dict[str, Any]
    ) -> Any:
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
                    f"SportScore geçerli JSON döndürmedi: {endpoint}"
                ) from exc

        except requests.Timeout as exc:
            raise SportScoreError(
                f"SportScore zaman aşımına uğradı: {endpoint}"
            ) from exc

        except requests.HTTPError as exc:
            status = (
                exc.response.status_code
                if exc.response is not None
                else "bilinmiyor"
            )

            raise SportScoreError(
                f"SportScore HTTP hatası: {status}, endpoint: {endpoint}"
            ) from exc

        except requests.RequestException as exc:
            raise SportScoreError(
                f"SportScore bağlantı hatası: {type(exc).__name__}"
            ) from exc

    def get_matches(
        self,
        sport: str = "football",
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        sport = self._validate_sport(sport)

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("limit tam sayı olmalı.")

        if not 1 <= limit <= 50:
            raise ValueError("limit 1 ile 50 arasında olmalı.")

        data = self._get(
            "matches",
            {
                "sport": sport,
                "limit": limit
            }
        )

        if isinstance(data, list):
            matches = data

        elif isinstance(data, dict):
            matches = data.get("matches")

        else:
            matches = None

        if not isinstance(matches, list):
            raise SportScoreError(
                "Maç listesi yanıtında geçerli matches listesi bulunamadı."
            )

        return [
            match for match in matches
            if isinstance(match, dict)
        ]

    def get_team_matches(
        self,
        sport: str,
        slug: str,
        limit: int = 20
    ) -> Any:
        sport = self._validate_sport(sport)

        if not isinstance(slug, str) or not slug.strip():
            raise ValueError("Takım slug geçerli bir metin olmalı.")

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("limit tam sayı olmalı.")

        if not 1 <= limit <= 30:
            raise ValueError("Takım geçmişi limiti 1 ile 30 arasında olmalı.")

        return self._get(
            "team",
            {
                "sport": sport,
                "slug": slug.strip(),
                "limit": limit
            }
        )

    def get_match_details(
        self,
        sport: str,
        match_id: Optional[str] = None,
        slug: Optional[str] = None
    ) -> Any:
        sport = self._validate_sport(sport)

        if match_id is not None:
            if not isinstance(match_id, str) or not match_id.strip():
                raise ValueError("match_id geçerli bir metin olmalı.")

            match_id = match_id.strip()

        if slug is not None:
            if not isinstance(slug, str) or not slug.strip():
                raise ValueError("slug geçerli bir metin olmalı.")

            slug = slug.strip()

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
        if (
            not isinstance(competition_slug, str)
            or not competition_slug.strip()
        ):
            raise ValueError("competition_slug geçerli olmalı.")

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("limit tam sayı olmalı.")

        if not 1 <= limit <= 30:
            raise ValueError("limit 1 ile 30 arasında olmalı.")

        return self._get(
            "leaders",
            {
                "sport": "basketball",
                "slug": competition_slug.strip(),
                "limit": limit
            }
        )

    def close(self):
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
