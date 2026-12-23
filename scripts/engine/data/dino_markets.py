"""Dino Markets client and strict iddaa_tr odds adapter.

The API is used only to read pre-match prices. It never places bets, and only
exactly identified SportScore fixtures with supported iddaa markets are priced.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import json
import math
import time
import unicodedata
from typing import Any, Callable, Mapping
from urllib.parse import urljoin

import requests

from ..errors import DataSourceError, DataValidationError
from ..schemas import Fixture
from .odds import IddaaOddsSnapshot


class DinoMarketsClient:
    """Small, bounded-retry HTTP client for the documented Dino Markets v2 API."""

    BASE_URL = "https://api.dino.markets/v2/"
    RETRYABLE_STATUSES = {429, 500, 502, 503, 504}

    def __init__(
        self,
        api_key: str,
        *,
        timeout: int = 20,
        session: requests.Session | None = None,
        max_retries: int = 2,
    ) -> None:
        if not isinstance(api_key, str) or not api_key.strip():
            raise DataValidationError("DINO_API_KEY eksik veya boş.")
        if isinstance(timeout, bool) or not isinstance(timeout, int) or timeout < 1:
            raise DataValidationError("Dino API timeout pozitif tam sayı olmalıdır.")
        if isinstance(max_retries, bool) or not isinstance(max_retries, int) or not 0 <= max_retries <= 4:
            raise DataValidationError("Dino API max_retries 0-4 arasında olmalıdır.")
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = session or requests.Session()
        self._owns_session = session is None
        self.session.headers.update({
            "Accept": "application/json",
            "Authorization": f"Bearer {api_key.strip()}",
            "User-Agent": "QuantitativeRiskEngine/8.0",
        })
        self.closed = False

    def close(self) -> None:
        if not self.closed and self._owns_session:
            self.session.close()
        self.closed = True

    @staticmethod
    def _retry_delay(response: Any, attempt: int) -> float:
        header = getattr(response, "headers", {}).get("Retry-After")
        if header:
            try:
                return min(5.0, max(0.0, float(header)))
            except (TypeError, ValueError):
                pass
        return min(4.0, 0.5 * (2 ** attempt))

    def _get(self, path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        if self.closed:
            raise DataSourceError("Dino Markets istemcisi kapatılmış.")
        if not isinstance(path, str) or not path or path.startswith("/") or ".." in path.split("/"):
            raise DataValidationError("Dino API rota adı geçersiz.")

        url = urljoin(self.BASE_URL, path)
        last_error = "unknown"
        for attempt in range(self.max_retries + 1):
            response = None
            try:
                response = self.session.get(url, params=dict(params or {}), timeout=self.timeout)
                status = int(response.status_code)
                if status in self.RETRYABLE_STATUSES and attempt < self.max_retries:
                    delay = self._retry_delay(response, attempt)
                    response.close()
                    response = None
                    if delay:
                        time.sleep(delay)
                    continue
                if status != 200:
                    request_id = getattr(response, "headers", {}).get("X-Request-Id")
                    suffix = f" request_id={request_id}" if request_id else ""
                    raise DataSourceError(f"Dino Markets HTTP {status}.{suffix}")
                try:
                    payload = response.json()
                except (ValueError, TypeError) as exc:
                    raise DataSourceError("Dino Markets geçerli JSON döndürmedi.") from exc
                if not isinstance(payload, dict):
                    raise DataSourceError("Dino Markets yanıtı JSON nesnesi değil.")
                return payload
            except DataSourceError:
                raise
            except requests.Timeout as exc:
                last_error = "TIMEOUT"
                if attempt >= self.max_retries:
                    raise DataSourceError("Dino Markets isteği zaman aşımına uğradı.") from exc
            except requests.RequestException as exc:
                last_error = type(exc).__name__
                if attempt >= self.max_retries:
                    raise DataSourceError(f"Dino Markets bağlantı hatası: {last_error}.") from exc
            finally:
                if response is not None:
                    response.close()
            if attempt < self.max_retries:
                time.sleep(min(4.0, 0.5 * (2 ** attempt)))
        raise DataSourceError(f"Dino Markets isteği başarısız: {last_error}.")

    def list_books(self) -> list[dict[str, Any]]:
        payload = self._get("books")
        rows = payload.get("books")
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise DataSourceError("Dino Markets /books yanıt şeması geçersiz.")
        return rows

    def list_leagues(self) -> list[dict[str, Any]]:
        payload = self._get("leagues")
        rows = payload.get("leagues")
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise DataSourceError("Dino Markets /leagues yanıt şeması geçersiz.")
        return rows

    def get_odds(
        self,
        league: str,
        *,
        start_after: str,
        start_before: str,
        markets: str,
        limit: int,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        if not isinstance(league, str) or not league.strip():
            raise DataValidationError("Dino lig kodu eksik.")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
            raise DataValidationError("Dino odds limit 1-100 arasında olmalıdır.")
        params: dict[str, Any] = {
            "league": league,
            "books": "iddaa_tr",
            "markets": markets,
            "start_after": start_after,
            "start_before": start_before,
            "limit": limit,
            "status": "scheduled,delayed",
        }
        if cursor:
            params["cursor"] = cursor
        payload = self._get("odds", params)
        events = payload.get("events")
        if not isinstance(events, list) or any(not isinstance(event, dict) for event in events):
            raise DataSourceError("Dino Markets /odds yanıtında geçerli events listesi yok.")
        return payload


class DinoIddaaOddsProvider:
    """Fetch and join iddaa_tr prices to SportScore fixtures without fuzzy names."""

    BOOK_KEY = "iddaa_tr"
    KICKOFF_TOLERANCE = timedelta(seconds=60)
    DEFAULT_MAX_MARKET_AGE = timedelta(minutes=15)
    # iddaa.com labels the NBA as "ABD Amerika Basketbol Ligi". Resolve this
    # only against exact, known NBA catalogue names; the provider slug itself
    # is always taken from the live Dino catalogue, never guessed.
    DEFAULT_LEAGUE_NAME_ALIASES = {
        "ABD Amerika Basketbol Ligi": (
            "nba",
            "national basketball association",
            "usa nba",
        ),
    }
    # iddaa.com publishes city-only NBA participant labels while the Dino
    # catalogue commonly uses official franchise names. These are exact,
    # one-to-one NBA identity aliases, not token/fuzzy matching.
    NBA_TEAM_ALIASES = {
        "atlanta": "atlanta hawks",
        "boston": "boston celtics",
        "brooklyn": "brooklyn nets",
        "charlotte": "charlotte hornets",
        "chicago": "chicago bulls",
        "cleveland": "cleveland cavaliers",
        "dallas": "dallas mavericks",
        "denver": "denver nuggets",
        "detroit": "detroit pistons",
        "golden state": "golden state warriors",
        "houston": "houston rockets",
        "indiana": "indiana pacers",
        "la clippers": "los angeles clippers",
        "la lakers": "los angeles lakers",
        "memphis": "memphis grizzlies",
        "miami": "miami heat",
        "milwaukee": "milwaukee bucks",
        "minnesota": "minnesota timberwolves",
        "new orleans": "new orleans pelicans",
        "new york": "new york knicks",
        "oklahoma": "oklahoma city thunder",
        "orlando": "orlando magic",
        "philadelphia": "philadelphia 76ers",
        "phoenix": "phoenix suns",
        "portland": "portland trail blazers",
        "sacramento": "sacramento kings",
        "san antonio": "san antonio spurs",
        "toronto": "toronto raptors",
        "utah": "utah jazz",
        "washington": "washington wizards",
    }
    DEFAULT_LEAGUE_ALIASES = {
        "Süper Lig": "turkey_super_league",
        "Super Lig": "turkey_super_league",
        "Turkish Super Lig": "turkey_super_league",
        "Turkish Super League": "turkey_super_league",
        # These codes were verified against the live /v2/leagues catalogue
        # on 2026-12-21. They are exact source-name aliases, not fuzzy guesses.
        "football:Saudi Arabia Division 1": "saudi_arabia_first_division",
        "Saudi Arabia Division 1": "saudi_arabia_first_division",
        "football:Oman Professional League": "oman_professional_league",
        "Oman Professional League": "oman_professional_league",
        "football:Tanzanian Premier League": "tanzania_premier_league",
        "Tanzanian Premier League": "tanzania_premier_league",
        "football:Kenyan Premier League": "kenya_premier_league",
        "Kenyan Premier League": "kenya_premier_league",
    }

    def __init__(
        self,
        client: DinoMarketsClient,
        *,
        max_odds_events: int = 60,
        max_league_queries: int = 20,
        max_pages_per_league: int = 3,
        max_market_age: timedelta = DEFAULT_MAX_MARKET_AGE,
        league_map: Mapping[str, str] | None = None,
        parity_verified: bool = False,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if isinstance(max_odds_events, bool) or not isinstance(max_odds_events, int) or not 1 <= max_odds_events <= 1000:
            raise DataValidationError("DINO_MAX_ODDS_EVENTS_PER_RUN 1-1000 arasında olmalıdır.")
        if isinstance(max_league_queries, bool) or not isinstance(max_league_queries, int) or not 1 <= max_league_queries <= 100:
            raise DataValidationError("DINO_MAX_LEAGUE_QUERIES 1-100 arasında olmalıdır.")
        if isinstance(max_pages_per_league, bool) or not isinstance(max_pages_per_league, int) or not 1 <= max_pages_per_league <= 10:
            raise DataValidationError("Dino sayfa sınırı 1-10 arasında olmalıdır.")
        if not isinstance(max_market_age, timedelta) or max_market_age <= timedelta(0):
            raise DataValidationError("Dino market yaş sınırı pozitif olmalıdır.")
        if not isinstance(parity_verified, bool):
            raise DataValidationError("parity_verified boolean olmalıdır.")
        self.client = client
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.parity_verified = parity_verified
        self.max_odds_events = max_odds_events
        self.max_league_queries = max_league_queries
        self.max_pages_per_league = max_pages_per_league
        self.max_market_age = max_market_age
        self.league_map = dict(self.DEFAULT_LEAGUE_ALIASES)
        self.league_map.update(league_map or {})

    def _current_time(self) -> datetime:
        current = self.clock()
        if (
            not isinstance(current, datetime)
            or current.tzinfo is None
            or current.utcoffset() is None
        ):
            raise DataValidationError("Dino saat kaynağı saat dilimli datetime döndürmelidir.")
        return current.astimezone(timezone.utc)

    @staticmethod
    def _normalize(value: Any) -> str:
        if not isinstance(value, str):
            return ""
        # Deliberately conservative: Unicode normalization, case and whitespace
        # only. No accent stripping, token similarity or fuzzy match.
        return " ".join(unicodedata.normalize("NFKC", value).casefold().split())

    @classmethod
    def _team_identity(cls, value: Any, sport: str) -> str:
        normalized = cls._normalize(value)
        if sport == "basketball":
            return cls.NBA_TEAM_ALIASES.get(normalized, normalized)
        return normalized

    @staticmethod
    def _parse_time(value: Any, field: str) -> datetime:
        if not isinstance(value, str) or not value.strip():
            raise DataValidationError(f"{field} saat dilimli ISO-8601 metni olmalıdır.")
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise DataValidationError(f"{field} ISO-8601 biçiminde değil.") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise DataValidationError(f"{field} saat dilimi içermelidir.")
        return parsed.astimezone(timezone.utc)

    @staticmethod
    def parse_league_map(raw: str | None) -> dict[str, str]:
        if raw is None or not raw.strip():
            return {}
        if len(raw) > 20_000:
            raise DataValidationError("DINO_LEAGUE_MAP_JSON 20 KB sınırını aşıyor.")
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataValidationError("DINO_LEAGUE_MAP_JSON geçerli JSON olmalıdır.") from exc
        if not isinstance(parsed, dict) or any(
            not isinstance(key, str) or not key.strip()
            or not isinstance(value, str) or not value.strip()
            for key, value in parsed.items()
        ):
            raise DataValidationError("DINO_LEAGUE_MAP_JSON metin->metin nesnesi olmalıdır.")
        return {key: value.strip() for key, value in parsed.items()}

    @staticmethod
    def _sport_matches(fixture_sport: str, provider_sport: Any) -> bool:
        sport = str(provider_sport or "").strip().casefold()
        if fixture_sport == "football":
            return sport in {"football", "soccer"}
        return fixture_sport == "basketball" and sport == "basketball"

    @classmethod
    def _league_name_candidates(cls, fixture: Fixture) -> set[str]:
        names = {cls._normalize(fixture.competition)}
        for source_name, aliases in cls.DEFAULT_LEAGUE_NAME_ALIASES.items():
            if cls._normalize(fixture.competition) == cls._normalize(source_name):
                names.update(cls._normalize(alias) for alias in aliases)
        return names

    def _resolve_league(self, fixture: Fixture, leagues: list[dict[str, Any]]) -> str | None:
        keys = (
            f"{fixture.sport}:{fixture.competition}",
            fixture.competition,
        )
        override = next(
            (self.league_map[key] for key in keys if key in self.league_map),
            None,
        )
        if override:
            matches = [
                row for row in leagues
                if row.get("league") == override
                and self._sport_matches(fixture.sport, row.get("sport"))
                and row.get("kind", "game") == "game"
            ]
        else:
            accepted_names = self._league_name_candidates(fixture)
            matches = [
                row for row in leagues
                if self._normalize(row.get("name")) in accepted_names
                and self._sport_matches(fixture.sport, row.get("sport"))
                and row.get("kind", "game") == "game"
            ]
        codes = {
            row.get("league") for row in matches
            if isinstance(row.get("league"), str) and row.get("league").strip()
        }
        return next(iter(codes)) if len(codes) == 1 else None

    @staticmethod
    def _side_name(event: Mapping[str, Any], side: str) -> str:
        value = event.get(side)
        if isinstance(value, Mapping) and isinstance(value.get("name"), str):
            return value["name"]
        participants = event.get("participants")
        if isinstance(participants, list):
            for participant in participants:
                if isinstance(participant, Mapping) and participant.get("role") == side:
                    name = participant.get("name")
                    if isinstance(name, str):
                        return name
        return ""

    @staticmethod
    def _line_key(value: Any) -> str | None:
        if value is None or isinstance(value, bool):
            return None
        try:
            number = Decimal(str(value))
        except (InvalidOperation, ValueError):
            return None
        if not number.is_finite():
            return None
        normalized = format(number.normalize(), "f")
        if "." not in normalized:
            normalized += ".0"
        return normalized.replace("-", "minus_").replace(".", "_")

    @staticmethod
    def _price(value: Any) -> float | None:
        if value is None or isinstance(value, bool):
            return None
        try:
            price = float(value)
        except (TypeError, ValueError, OverflowError):
            return None
        if not math.isfinite(price) or not 1.0 < price <= 10000.0:
            return None
        return price

    def _market_prices(
        self, event: Mapping[str, Any], fixture: Fixture, now: datetime
    ) -> tuple[dict[str, float], int]:
        result: dict[str, float] = {}
        ambiguous_keys: set[str] = set()
        stale_markets = 0
        books = event.get("books")
        if not isinstance(books, list):
            return result, stale_markets
        selected_books = [
            book for book in books
            if isinstance(book, Mapping) and book.get("key") == self.BOOK_KEY
        ]
        if len(selected_books) != 1:
            return result, stale_markets
        markets = selected_books[0].get("markets")
        if not isinstance(markets, list):
            return result, stale_markets

        for market in markets:
            if not isinstance(market, Mapping):
                continue
            if (
                market.get("period") != "game"
                or market.get("main") is not True
                or market.get("paused") is not False
            ):
                continue
            try:
                updated_at = self._parse_time(
                    market.get("updated_at"), "market.updated_at"
                )
            except DataValidationError:
                stale_markets += 1
                continue
            if (
                updated_at > now + timedelta(minutes=5)
                or now - updated_at > self.max_market_age
            ):
                stale_markets += 1
                continue

            outcomes = market.get("outcomes")
            if not isinstance(outcomes, list):
                continue
            side_rows: dict[str, Mapping[str, Any]] = {}
            duplicate_side = False
            for outcome in outcomes:
                if not isinstance(outcome, Mapping):
                    continue
                side = outcome.get("side")
                if not isinstance(side, str):
                    continue
                if side in side_rows:
                    duplicate_side = True
                    break
                side_rows[side] = outcome
            if duplicate_side:
                continue

            def price_for(side: str) -> float | None:
                row = side_rows.get(side)
                return self._price(row.get("price")) if row else None

            market_key = market.get("key")
            mapped: dict[str, float] = {}

            if fixture.sport == "football" and market_key == "moneyline_3way":
                home, draw, away = (
                    price_for("home"), price_for("draw"), price_for("away")
                )
                if home is not None and draw is not None and away is not None:
                    mapped = {
                        "home_win": home,
                        "draw": draw,
                        "away_win": away,
                    }

            elif fixture.sport == "basketball" and market_key == "moneyline":
                home, away = price_for("home"), price_for("away")
                if home is not None and away is not None:
                    mapped = {"home_win": home, "away_win": away}

            elif fixture.sport == "basketball" and market_key == "spread":
                # The model expresses home-margin-over probabilities. Only the
                # home-side handicap price maps directly to that probability;
                # the away-side price is not inverted or guessed.
                home_row = side_rows.get("home")
                home_price = price_for("home")
                try:
                    home_point = Decimal(str(home_row.get("point"))) if home_row else None
                except (InvalidOperation, ValueError):
                    home_point = None
                if (
                    home_price is not None
                    and home_point is not None
                    and home_point.is_finite()
                ):
                    home_line = self._line_key(-home_point)
                    if home_line:
                        mapped = {f"home_margin_over_{home_line}": home_price}

            elif market_key == "total":
                line = self._line_key(market.get("line"))
                over, under = price_for("over"), price_for("under")
                if line and over is not None and under is not None:
                    mapped = {
                        f"over_{line}": over,
                        f"under_{line}": under,
                    }

            if not mapped:
                continue
            for key, price in mapped.items():
                if key in result:
                    ambiguous_keys.add(key)
                else:
                    result[key] = price

        for key in ambiguous_keys:
            result.pop(key, None)
        return result, stale_markets

    def fetch_for_fixtures(
        self,
        fixtures: list[Fixture],
        *,
        now: datetime | None = None,
    ) -> tuple[IddaaOddsSnapshot, dict[str, Any]]:
        reference = now or datetime.now(timezone.utc)
        if not isinstance(reference, datetime) or reference.tzinfo is None or reference.utcoffset() is None:
            raise DataValidationError("Dino odds fetch zamanı saat dilimli datetime olmalıdır.")
        reference = reference.astimezone(timezone.utc)
        if not isinstance(fixtures, list) or any(not isinstance(item, Fixture) for item in fixtures):
            raise DataValidationError("Dino odds için Fixture listesi gereklidir.")

        upcoming = [
            fixture for fixture in fixtures
            if fixture.sport in {"football", "basketball"}
            and fixture.kickoff.astimezone(timezone.utc) > reference
        ]
        stats: dict[str, Any] = {
            "status": "SUCCEEDED",
            "fixtures_considered": len(upcoming),
            "leagues_queried": 0,
            "unmapped_competitions": [],
            "events_returned": 0,
            "events_examined": 0,
            "priced_events_returned": 0,
            "event_not_prematch_skipped": 0,
            "event_sport_mismatch_skipped": 0,
            "event_league_mismatch_skipped": 0,
            "event_missing_participants_skipped": 0,
            "event_team_name_mismatch_skipped": 0,
            "team_name_mismatch_samples": [],
            "event_kickoff_mismatch_skipped": 0,
            "event_invalid_kickoff_skipped": 0,
            "event_missing_id_skipped": 0,
            "events_identity_matched": 0,
            "events_without_usable_markets": 0,
            "events_matched": 0,
            "fixtures_priced": 0,
            "prices_mapped": 0,
            "stale_markets_skipped": 0,
            "ambiguous_events_skipped": 0,
            "mapped_competitions": [],
            "budget_limit_events": self.max_odds_events,
            "budget_used_events": 0,
            "budget_exhausted": False,
        }
        if not upcoming:
            return IddaaOddsSnapshot(
                "iddaa_tr", reference, {},
                source="dino.markets:iddaa_tr",
                parity_verified=self.parity_verified,
            ), stats

        books = self.client.list_books()
        if not any(row.get("key") == self.BOOK_KEY for row in books):
            raise DataSourceError("Dino Markets /books kataloğunda iddaa_tr kaynağı bulunamadı.")
        leagues = self.client.list_leagues()

        grouped: dict[tuple[str, str], list[Fixture]] = {}
        for fixture in upcoming:
            code = self._resolve_league(fixture, leagues)
            if not code:
                label = f"{fixture.sport}:{fixture.competition}"
                if label not in stats["unmapped_competitions"]:
                    stats["unmapped_competitions"].append(label)
                continue
            grouped.setdefault((fixture.sport, code), []).append(fixture)
            label = f"{fixture.sport}:{fixture.competition}"
            if label not in stats["mapped_competitions"]:
                stats["mapped_competitions"].append(label)

        stats["unmapped_competition_count"] = len(stats["unmapped_competitions"])
        stats["mapped_competition_count"] = len(stats["mapped_competitions"])
        ordered_groups = sorted(
            grouped.items(),
            key=lambda item: min(f.kickoff for f in item[1]),
        )
        if len(ordered_groups) > self.max_league_queries:
            ordered_groups = ordered_groups[:self.max_league_queries]
            stats["league_query_limit_reached"] = True

        start_after = reference.isoformat().replace("+00:00", "Z")
        as_of_values: list[datetime] = []
        event_matches: dict[str, list[tuple[Mapping[str, Any], Fixture, datetime]]] = {}
        remaining = self.max_odds_events

        for (sport, league_code), group_fixtures in ordered_groups:
            if remaining <= 0:
                stats["budget_exhausted"] = True
                break
            stats["leagues_queried"] += 1
            start_before = max(f.kickoff for f in group_fixtures).astimezone(
                timezone.utc
            ).isoformat().replace("+00:00", "Z")
            markets = "moneyline_3way,total" if sport == "football" else "moneyline,spread,total"
            cursor = None
            pages = 0
            while pages < self.max_pages_per_league and remaining > 0:
                limit = min(100, remaining)
                payload = self.client.get_odds(
                    league_code,
                    start_after=start_after,
                    start_before=start_before,
                    markets=markets,
                    limit=limit,
                    cursor=cursor,
                )
                pages += 1
                page_as_of = self._parse_time(payload.get("as_of"), "as_of")
                # Dino's as_of is the time that this response was built. The
                # fixture feed can take several minutes, so never compare it
                # to the V8 run-start timestamp. Measure freshness at response
                # receipt, then use that page's as_of for updated_at age checks.
                response_received_at = self._current_time()
                response_age = response_received_at - page_as_of
                if (
                    page_as_of > response_received_at + timedelta(minutes=5)
                    or response_age > self.max_market_age
                ):
                    raise DataSourceError(
                        "Dino Markets as_of yanıtı güncel değil: "
                        f"yaş={int(response_age.total_seconds())}s, "
                        f"izin_verilen={int(self.max_market_age.total_seconds())}s."
                    )
                as_of_values.append(page_as_of)
                events = payload["events"]
                stats["events_returned"] += len(events)

                for event in events:
                    stats["events_examined"] += 1
                    returned_books = event.get("books")
                    if isinstance(returned_books, list) and any(
                        isinstance(book, Mapping) and book.get("key") == self.BOOK_KEY
                        for book in returned_books
                    ):
                        stats["priced_events_returned"] += 1
                        remaining -= 1
                        stats["budget_used_events"] += 1

                    if (
                        event.get("kind", "game") != "game"
                        or event.get("live") is True
                        or event.get("status") not in {"scheduled", "delayed"}
                    ):
                        stats["event_not_prematch_skipped"] += 1
                        continue
                    event_sport = str(event.get("sport") or "").casefold()
                    if not self._sport_matches(sport, event_sport):
                        stats["event_sport_mismatch_skipped"] += 1
                        continue
                    if event.get("league") != league_code:
                        stats["event_league_mismatch_skipped"] += 1
                        continue
                    provider_home = self._side_name(event, "home")
                    provider_away = self._side_name(event, "away")
                    home = self._team_identity(provider_home, sport)
                    away = self._team_identity(provider_away, sport)
                    if not home or not away:
                        stats["event_missing_participants_skipped"] += 1
                        continue
                    named_candidates = [
                        fixture for fixture in group_fixtures
                        if self._team_identity(fixture.home_name, fixture.sport) == home
                        and self._team_identity(fixture.away_name, fixture.sport) == away
                    ]
                    if not named_candidates:
                        stats["event_team_name_mismatch_skipped"] += 1
                        if len(stats["team_name_mismatch_samples"]) < 20:
                            stats["team_name_mismatch_samples"].append({
                                "fixture_candidates": [
                                    {"home": fixture.home_name, "away": fixture.away_name}
                                    for fixture in group_fixtures[:5]
                                ],
                                "provider_home": provider_home,
                                "provider_away": provider_away,
                                "sport": sport,
                                "league": league_code,
                            })
                        continue
                    try:
                        kickoff = self._parse_time(event.get("start_time"), "event.start_time")
                    except DataValidationError:
                        stats["event_invalid_kickoff_skipped"] += 1
                        continue

                    candidates = [
                        fixture for fixture in named_candidates
                        if abs((fixture.kickoff.astimezone(timezone.utc) - kickoff).total_seconds())
                        <= self.KICKOFF_TOLERANCE.total_seconds()
                    ]
                    if not candidates:
                        stats["event_kickoff_mismatch_skipped"] += 1
                        continue
                    if len(candidates) != 1:
                        stats["ambiguous_events_skipped"] += 1
                        continue
                    fixture = candidates[0]
                    event_id = event.get("id")
                    if not isinstance(event_id, str) or not event_id.strip():
                        stats["event_missing_id_skipped"] += 1
                        continue
                    stats["events_identity_matched"] += 1
                    event_matches.setdefault(fixture.identity, []).append((event, fixture, page_as_of))

                cursor = payload.get("next_cursor")
                if not isinstance(cursor, str) or not cursor:
                    break
            if remaining <= 0:
                stats["budget_exhausted"] = True

        mapped: dict[tuple[str, str, str], dict[str, float]] = {}
        for fixture_identity, matches in event_matches.items():
            if len(matches) != 1:
                stats["ambiguous_events_skipped"] += 1
                continue
            event, fixture, page_as_of = matches[0]
            prices, stale = self._market_prices(event, fixture, page_as_of)
            stats["stale_markets_skipped"] += stale
            if not prices:
                stats["events_without_usable_markets"] += 1
                continue
            key = (
                fixture.sport.casefold(),
                fixture.provider.casefold(),
                fixture.provider_match_id,
            )
            if key in mapped:
                stats["ambiguous_events_skipped"] += 1
                mapped.pop(key, None)
                continue
            mapped[key] = prices
            stats["events_matched"] += 1
            stats["fixtures_priced"] += 1
            stats["prices_mapped"] += len(prices)

        captured_at = min(as_of_values) if as_of_values else reference
        snapshot = IddaaOddsSnapshot(
            bookmaker="iddaa_tr",
            captured_at=captured_at,
            fixtures=mapped,
            source="dino.markets:iddaa_tr",
            parity_verified=self.parity_verified,
        )
        return snapshot, stats
