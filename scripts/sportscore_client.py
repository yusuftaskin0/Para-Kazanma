
import json
import os
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

import requests


BASE_URL = "https://sportscore.com"

MATCHES_ENDPOINT = f"{BASE_URL}/api/widget/matches/"
FIXTURES_ENDPOINT = f"{BASE_URL}/api/v1/fixtures/"

TIMEOUT = 25
DEFAULT_LIMIT = 50
FIXTURE_LIMIT = 200

TURKEY_TZ = ZoneInfo("Europe/Istanbul")

SUPPORTED_SPORTS = (
    "football",
    "basketball",
    "tennis",
)


class SportScoreError(Exception):
    """SportScore API bağlantı veya veri hatası."""


class SportScoreClient:

    def __init__(self):

        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "Para-Kazanma-Analysis/1.0"
        })

        api_key = os.getenv("SPORTSCORE_API_KEY")

        if api_key:
            self.session.headers.update({
                "X-Api-Key": api_key
            })

    @staticmethod
    def _validate_sport(sport: str):

        if sport not in SUPPORTED_SPORTS:
            raise ValueError(
                f"Desteklenmeyen spor: {sport}. "
                f"Desteklenenler: {SUPPORTED_SPORTS}"
            )

    @staticmethod
    def _validate_limit(limit: int):

        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or limit < 1
        ):
            raise ValueError("limit pozitif bir tam sayı olmalı.")

    @staticmethod
    def _extract_matches(data: Any) -> List[Dict[str, Any]]:

        if isinstance(data, list):
            matches = data

        elif isinstance(data, dict):

            matches = data.get("matches")

            if matches is None:
                matches = data.get("fixtures")

            if matches is None:
                nested = data.get("data")

                if isinstance(nested, dict):
                    matches = nested.get("matches")

                elif isinstance(nested, list):
                    matches = nested

        else:
            matches = None

        if not isinstance(matches, list):
            raise SportScoreError(
                "API yanıtında maç listesi bulunamadı."
            )

        if not all(isinstance(match, dict) for match in matches):
            raise SportScoreError(
                "API maç listesinde beklenmeyen veri bulundu."
            )

        return matches

    def _get_json(
        self,
        endpoint: str,
        params: Dict[str, Any]
    ) -> Any:

        try:

            response = self.session.get(
                endpoint,
                params=params,
                timeout=TIMEOUT
            )

            response.raise_for_status()

        except requests.RequestException as exc:

            raise SportScoreError(
                f"SportScore API isteği başarısız: {exc}"
            ) from exc

        try:

            return response.json()

        except ValueError as exc:

            raise SportScoreError(
                "SportScore geçerli JSON döndürmedi."
            ) from exc

    def get_matches(
        self,
        sport: str,
        limit: int = DEFAULT_LIMIT
    ) -> List[Dict[str, Any]]:

        self._validate_sport(sport)
        self._validate_limit(limit)

        params = {
            "sport": sport,
            "limit": min(limit, 50),
            "src": "para-kazanma-analysis"
        }

        data = self._get_json(
            MATCHES_ENDPOINT,
            params
        )

        return self._extract_matches(data)

    def get_fixtures_by_utc_date(
        self,
        sport: str,
        fixture_date: date,
        limit: int = FIXTURE_LIMIT
    ) -> List[Dict[str, Any]]:

        self._validate_sport(sport)
        self._validate_limit(limit)

        if not isinstance(fixture_date, date):
            raise ValueError(
                "fixture_date bir datetime.date nesnesi olmalı."
            )

        params = {
            "sport": sport,
            "date": fixture_date.isoformat(),
            "limit": limit,
            "src": "para-kazanma-analysis"
        }

        data = self._get_json(
            FIXTURES_ENDPOINT,
            params
        )

        return self._extract_matches(data)

    @staticmethod
    def _get_turkey_utc_dates(
        now: datetime = None
    ) -> List[date]:

        if now is None:
            now = datetime.now(TURKEY_TZ)

        elif now.tzinfo is None:
            raise ValueError(
                "now parametresi saat dilimi bilgisi içermeli."
            )

        else:
            now = now.astimezone(TURKEY_TZ)

        today = now.date()
        day_after_tomorrow = today + timedelta(days=2)

        start_local = datetime.combine(
            today,
            time.min,
            tzinfo=TURKEY_TZ
        )

        end_local = datetime.combine(
            day_after_tomorrow,
            time.min,
            tzinfo=TURKEY_TZ
        )

        start_utc = start_local.astimezone(timezone.utc)
        end_utc = end_local.astimezone(timezone.utc)

        first_date = start_utc.date()
        last_date = (end_utc - timedelta(microseconds=1)).date()

        dates = []

        current = first_date

        while current <= last_date:
            dates.append(current)
            current += timedelta(days=1)

        return dates

    @staticmethod
    def _match_key(match: Dict[str, Any]) -> str:

        for field in (
            "id",
            "match_id",
            "event_id",
            "slug"
        ):

            value = match.get(field)

            if value is not None:
                return f"{field}:{value}"

        return json.dumps(
            match,
            sort_keys=True,
            ensure_ascii=False,
            default=str
        )

    def get_today_and_tomorrow_fixtures(
        self,
        sport: str,
        now: datetime = None
    ) -> List[Dict[str, Any]]:

        self._validate_sport(sport)

        utc_dates = self._get_turkey_utc_dates(now)

        collected = []
        seen = set()

        for fixture_date in utc_dates:

            matches = self.get_fixtures_by_utc_date(
                sport=sport,
                fixture_date=fixture_date
            )

            for match in matches:

                key = self._match_key(match)

                if key in seen:
                    continue

                seen.add(key)
                collected.append(match)

        return collected

    def get_football_matches(
        self,
        limit: int = DEFAULT_LIMIT
    ):

        return self.get_matches("football", limit)

    def get_basketball_matches(
        self,
        limit: int = DEFAULT_LIMIT
    ):

        return self.get_matches("basketball", limit)

    def test_connection(self):

        results = {}

        for sport in SUPPORTED_SPORTS:

            try:

                fixtures = self.get_today_and_tomorrow_fixtures(
                    sport
                )

                results[sport] = {
                    "success": True,
                    "fixture_count": len(fixtures)
                }

            except Exception as exc:

                results[sport] = {
                    "success": False,
                    "error": str(exc)
                }

        return results


if __name__ == "__main__":

    client = SportScoreClient()

    print("SPORTSCORE API BAĞLANTI TESTİ")
    print("=" * 45)

    print(
        "Türkiye tarihi:",
        datetime.now(TURKEY_TZ).strftime("%Y-%m-%d %H:%M")
    )

    for sport, result in client.test_connection().items():

        print(f"\n{sport.upper()}")

        if result["success"]:

            print("Bağlantı: BAŞARILI")
            print(
                "Bugün ve yarın bulunan maç:",
                result["fixture_count"]
            )

        else:

            print("Bağlantı: BAŞARISIZ")
            print("Hata:", result["error"])
