
import requests
from typing import Any, Dict, List

BASE_URL = "https://sportscore.com"
MATCHES_ENDPOINT = f"{BASE_URL}/api/widget/matches/"

TIMEOUT = 25
DEFAULT_LIMIT = 50


class SportScoreError(Exception):
    """SportScore API bağlantı veya veri hatası."""


class SportScoreClient:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "Para-Kazanma-Analysis/1.0"
        })

    def get_matches(
        self,
        sport: str,
        limit: int = DEFAULT_LIMIT
    ) -> List[Dict[str, Any]]:

        if sport not in ("football", "basketball"):
            raise ValueError(
                "Desteklenmeyen spor: " + str(sport)
            )

        if not isinstance(limit, int) or not 1 <= limit <= 50:
            raise ValueError("limit 1 ile 50 arasında olmalı.")

        params = {
            "sport": sport,
            "limit": limit,
            "src": "para-kazanma-analysis"
        }

        try:
            response = self.session.get(
                MATCHES_ENDPOINT,
                params=params,
                timeout=TIMEOUT
            )
            response.raise_for_status()

        except requests.RequestException as exc:
            raise SportScoreError(
                f"{sport} API isteği başarısız: {exc}"
            ) from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise SportScoreError(
                "API geçerli JSON döndürmedi."
            ) from exc

        if not isinstance(data, dict):
            raise SportScoreError(
                "API yanıtı beklenen JSON nesnesi değil."
            )

        matches = data.get("matches")

        if not isinstance(matches, list):
            raise SportScoreError(
                "API yanıtında beklenen matches listesi bulunamadı."
            )

        return matches

    def get_football_matches(self, limit=DEFAULT_LIMIT):
        return self.get_matches("football", limit)

    def get_basketball_matches(self, limit=DEFAULT_LIMIT):
        return self.get_matches("basketball", limit)

    def test_connection(self):
        results = {}

        for sport in ("football", "basketball"):
            try:
                matches = self.get_matches(sport, limit=5)
                results[sport] = {
                    "success": True,
                    "match_count": len(matches)
                }
            except Exception as exc:
                results[sport] = {
                    "success": False,
                    "error": str(exc)
                }

        return results


if __name__ == "__main__":
    client = SportScoreClient()
    results = client.test_connection()

    print("SPORTSCORE API BAĞLANTI TESTİ")
    print("=" * 40)

    for sport, result in results.items():
        print(f"\n{sport.upper()}")

        if result["success"]:
            print("Bağlantı: BAŞARILI")
            print("Maç sayısı:", result["match_count"])
        else:
            print("Bağlantı: BAŞARISIZ")
            print("Hata:", result["error"])
