"""Direct read-only iddaa.com sportsbook odds adapter for V8.

Matches are joined only by exact teams, exact competition (or an explicit
operator-supplied alias), and a tight kickoff window. Exact MBS=1 and MBS=2
events may be priced; downstream selection keeps MBS=2 coupon-only. The adapter
never places bets.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from email.utils import parsedate_to_datetime
import json
import math
import re
import time
import unicodedata
from typing import Any, Callable, Mapping

import requests

from ..errors import DataSourceError, DataValidationError
from ..schemas import Fixture
from .odds import IddaaOddsSnapshot


class IddaaComClient:
    BASE_URL = "https://sportsbookv2.iddaa.com/sportsbook"
    RETRYABLE = {429, 500, 502, 503, 504}

    def __init__(self, *, timeout: int = 15, session: requests.Session | None = None, max_retries: int = 1):
        if isinstance(timeout, bool) or not isinstance(timeout, int) or timeout < 1:
            raise DataValidationError("iddaa.com timeout pozitif tam sayı olmalıdır.")
        if isinstance(max_retries, bool) or not isinstance(max_retries, int) or not 0 <= max_retries <= 3:
            raise DataValidationError("iddaa.com max_retries 0-3 arasında olmalıdır.")
        self.timeout, self.max_retries = timeout, max_retries
        self.session = session or requests.Session()
        self._owns_session = session is None
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "QuantitativeRiskEngine/8.0",
        })
        self._source_timestamp_observations: list[dict[str, Any]] = []
        self._payload_field_counts: dict[str, dict[str, int]] = {
            "event": {}, "event_detail": {}, "market": {}, "outcome": {},
        }
        self._payload_schema_observations: dict[str, int] = {
            "event": 0, "event_detail": 0, "market": 0, "outcome": 0,
        }
        self._timestamp_candidate_field_types: dict[str, dict[str, int]] = {}
        self.closed = False

    def close(self) -> None:
        if not self.closed and self._owns_session:
            self.session.close()
        self.closed = True

    @staticmethod
    def _parse_http_last_modified(value: Any) -> datetime | None:
        if not isinstance(value, str) or not value.strip():
            return None
        try:
            parsed = parsedate_to_datetime(value)
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed.astimezone(timezone.utc)
        except (TypeError, ValueError, OverflowError):
            return None

    @staticmethod
    def _parse_http_age_seconds(value: Any) -> int | None:
        if isinstance(value, bool):
            return None
        if isinstance(value, int):
            return value if value >= 0 else None
        if isinstance(value, str) and value.strip().isdigit():
            return int(value.strip())
        return None

    def _record_price_payload_schema(
        self, endpoint: str, payload: Mapping[str, Any]
    ) -> None:
        """Record bounded field-name/type diagnostics; never interpret candidate values as freshness."""
        data = payload.get("data")
        if not isinstance(data, Mapping):
            return
        if endpoint == "iddaa.com events":
            rows = data.get("events")
            bucket = "event"
        elif endpoint.startswith("iddaa.com event/"):
            rows = [data]
            bucket = "event_detail"
        else:
            return
        if not isinstance(rows, list):
            return

        candidate_pattern = re.compile(
            r"(updated|update|modified|modify|last.?change|change.?time|"
            r"timestamp|created|revision|version|refresh)",
            re.IGNORECASE,
        )

        def record_fields(target: str, row: Mapping[str, Any]) -> None:
            self._payload_schema_observations[target] += 1
            counts = self._payload_field_counts[target]
            for raw_key, value in row.items():
                field = str(raw_key)[:80]
                counts[field] = counts.get(field, 0) + 1
                if candidate_pattern.search(field):
                    path = f"{target}.{field}"
                    value_type = "null" if value is None else type(value).__name__
                    types = self._timestamp_candidate_field_types.setdefault(path, {})
                    types[value_type] = types.get(value_type, 0) + 1

        for row in rows:
            if not isinstance(row, Mapping):
                continue
            record_fields(bucket, row)
            markets = row.get("m")
            if isinstance(markets, list):
                for market in markets:
                    if not isinstance(market, Mapping):
                        continue
                    record_fields("market", market)
                    # Odds update metadata, when present, may be attached to
                    # an individual outcome rather than the market container.
                    outcomes = market.get("o")
                    if isinstance(outcomes, list):
                        for outcome in outcomes:
                            if isinstance(outcome, Mapping):
                                record_fields("outcome", outcome)

    def source_timestamp_evidence(self) -> dict[str, Any]:
        """Separate source update proof from HTTP cache/response diagnostics."""
        observations = list(self._source_timestamp_observations)
        timestamps = [
            row["last_modified_at"]
            for row in observations
            if isinstance(row.get("last_modified_at"), datetime)
        ]
        missing = len(observations) - len(timestamps)
        complete = bool(observations) and missing == 0
        oldest = min(timestamps) if timestamps else None
        newest = max(timestamps) if timestamps else None
        ages = [
            row["age_seconds"] for row in observations
            if isinstance(row.get("age_seconds"), int)
        ]
        age_headers_present = sum(bool(row.get("age_header_present")) for row in observations)
        age_invalid_count = sum(
            bool(row.get("age_header_present")) and not isinstance(row.get("age_seconds"), int)
            for row in observations
        )
        http_dates = [
            row["http_date_at"] for row in observations
            if isinstance(row.get("http_date_at"), datetime)
        ]
        cache_controls = sorted({
            row["cache_control"] for row in observations
            if isinstance(row.get("cache_control"), str) and row["cache_control"]
        })
        return {
            "verified": complete,
            "response_capture_verified": (
                bool(observations)
                # Age is optional under HTTP. If present, it must parse and
                # remain <= 15 minutes; absence is not treated as an age value.
                and age_invalid_count == 0
                and max(ages, default=0) <= 900
                and len(http_dates) == len(observations)
                and sum(bool(row.get("cache_control")) for row in observations) == len(observations)
                and all(
                    "no-store" in str(row.get("cache_control", "")).casefold()
                    and "no-cache" in str(row.get("cache_control", "")).casefold()
                    for row in observations
                )
            ),
            "http_date_oldest_observed": min(http_dates).isoformat() if http_dates else None,
            "http_date_newest_observed": max(http_dates).isoformat() if http_dates else None,
            "source": "HTTP Last-Modified" if complete else None,
            "observation_count": len(observations),
            "missing_count": missing,
            "source_updated_at": oldest.isoformat() if complete and oldest else None,
            "oldest_observed_at": oldest.isoformat() if oldest else None,
            "newest_observed_at": newest.isoformat() if newest else None,
            # These headers are diagnostic only. They do not establish when the
            # bookmaker last changed the odds and never unlock EV or betting.
            "http_date_observation_count": sum(
                isinstance(row.get("http_date_at"), datetime) for row in observations
            ),
            "http_age_observation_count": len(ages),
            "http_age_header_present_count": age_headers_present,
            "http_age_invalid_count": age_invalid_count,
            "http_age_seconds_max": max(ages) if ages else None,
            "http_cache_control_observation_count": sum(
                bool(row.get("cache_control")) for row in observations
            ),
            "http_cache_control_values": cache_controls[:10],
            "http_etag_observation_count": sum(
                bool(row.get("etag_present")) for row in observations
            ),
            "http_expires_observation_count": sum(
                isinstance(row.get("expires_at"), datetime) for row in observations
            ),
            # Payload schema information is diagnostic only. Candidate names and
            # value types are exposed without treating any field as a source clock.
            "payload_schema_observations": dict(self._payload_schema_observations),
            "payload_field_counts": {
                bucket: dict(sorted(counts.items())[:80])
                for bucket, counts in self._payload_field_counts.items()
            },
            "timestamp_candidate_field_types": {
                key: dict(sorted(value_types.items()))
                for key, value_types in sorted(self._timestamp_candidate_field_types.items())[:80]
            },
        }

    def _get_url(self, url: str, params: Mapping[str, Any] | None = None, *, endpoint: str) -> dict[str, Any]:
        if self.closed:
            raise DataSourceError("iddaa.com istemcisi kapatılmış.")
        last_error = "unknown"
        for attempt in range(self.max_retries + 1):
            response = None
            try:
                response = self.session.get(
                    url,
                    params=dict(params or {}),
                    timeout=self.timeout,
                )
                status = int(response.status_code)
                if status in self.RETRYABLE and attempt < self.max_retries:
                    response.close()
                    response = None
                    time.sleep(min(2.0, 0.5 * (2 ** attempt)))
                    continue
                if status != 200:
                    # The score endpoint has returned sporadic HTTP 400 responses
                    # for individual basketball dates. Preserve a short, sanitized
                    # provider body so the report can distinguish date validation,
                    # upstream gateway, and endpoint-contract failures without
                    # logging headers, cookies, or unbounded response payloads.
                    detail = ""
                    if endpoint.startswith("iddaa.com live-results"):
                        raw_detail = getattr(response, "text", None)
                        if isinstance(raw_detail, str) and raw_detail.strip():
                            detail = " ".join(raw_detail.split())[:240]
                    suffix = f" response={detail!r}" if detail else ""
                    raise DataSourceError(f"{endpoint} HTTP {status}.{suffix}")
                # Last-Modified alone proves the bookmaker resource update time.
                # Date/Age/Cache-Control are collected separately to prove only
                # that this HTTP response was freshly revalidated/captured; they
                # must never be labelled as the bookmaker's market-change time.
                if endpoint == "iddaa.com events" or endpoint.startswith("iddaa.com event/"):
                    headers = getattr(response, "headers", {})
                    header_get = headers.get if hasattr(headers, "get") else lambda _key: None
                    raw_last_modified = header_get("Last-Modified")
                    raw_date = header_get("Date")
                    raw_age = header_get("Age")
                    raw_cache_control = header_get("Cache-Control")
                    raw_etag = header_get("ETag")
                    raw_expires = header_get("Expires")
                    self._source_timestamp_observations.append({
                        "endpoint": endpoint,
                        "last_modified_at": self._parse_http_last_modified(raw_last_modified),
                        "http_date_at": self._parse_http_last_modified(raw_date),
                        "age_seconds": self._parse_http_age_seconds(raw_age),
                        "age_header_present": isinstance(raw_age, str) and bool(raw_age.strip()),
                        "cache_control": (
                            raw_cache_control.strip()[:240]
                            if isinstance(raw_cache_control, str) else None
                        ),
                        "etag_present": isinstance(raw_etag, str) and bool(raw_etag.strip()),
                        "expires_at": self._parse_http_last_modified(raw_expires),
                    })
                try:
                    payload = response.json()
                except (ValueError, TypeError) as exc:
                    raise DataSourceError(f"{endpoint} geçerli JSON döndürmedi.") from exc
                if not isinstance(payload, dict) or payload.get("isSuccess") is not True:
                    raise DataSourceError(f"{endpoint} yanıt sözleşmesi/isSuccess doğrulaması başarısız.")
                if endpoint == "iddaa.com events" or endpoint.startswith("iddaa.com event/"):
                    self._record_price_payload_schema(endpoint, payload)
                return payload
            except DataSourceError:
                raise
            except requests.Timeout as exc:
                last_error = "TIMEOUT"
                if attempt >= self.max_retries:
                    raise DataSourceError(f"{endpoint} isteği zaman aşımına uğradı.") from exc
            except requests.RequestException as exc:
                last_error = type(exc).__name__
                if attempt >= self.max_retries:
                    raise DataSourceError(f"{endpoint} bağlantı hatası: {last_error}.") from exc
            finally:
                if response is not None:
                    response.close()
            if attempt < self.max_retries:
                time.sleep(min(2.0, 0.5 * (2 ** attempt)))
        raise DataSourceError(f"{endpoint} isteği başarısız: {last_error}.")

    def _get(self, path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._get_url(
            f"{self.BASE_URL}/{path.lstrip('/')}",
            params,
            endpoint=f"iddaa.com {path}",
        )

    def get_events(self, sport_id: int) -> list[dict[str, Any]]:
        if sport_id not in {1, 2}:
            raise DataValidationError("iddaa.com sport_id yalnızca 1 (futbol) veya 2 (basketbol) olabilir.")
        payload = self._get("events", {"st": sport_id, "type": 0, "version": 0})
        data = payload.get("data")
        events = data.get("events") if isinstance(data, Mapping) else None
        if not isinstance(events, list) or any(not isinstance(row, dict) for row in events):
            raise DataSourceError(f"iddaa.com sport_id={sport_id} events listesi geçersiz.")
        return events

    def get_event_details(self, event_id: str | int) -> dict[str, Any]:
        """Fetch one exact iddaa event detail record; IDs stay in the iddaa namespace."""
        if isinstance(event_id, bool) or not isinstance(event_id, (str, int)):
            raise DataValidationError("iddaa event_id metin veya tam sayı olmalıdır.")
        identifier = str(event_id).strip()
        if not identifier or len(identifier) > 80 or not all(ch.isascii() and (ch.isalnum() or ch in "-_") for ch in identifier):
            raise DataValidationError("iddaa event_id biçimi geçersiz.")
        payload = self._get(f"event/{identifier}")
        data = payload.get("data")
        if not isinstance(data, Mapping):
            raise DataSourceError("iddaa.com event detail data nesnesi geçersiz.")
        returned_id = data.get("i", data.get("id"))
        if returned_id is not None and str(returned_id).strip() != identifier:
            raise DataSourceError("iddaa.com event detail kimliği istenen event_id ile eşleşmiyor.")
        markets = data.get("m")
        if not isinstance(markets, list) or any(not isinstance(row, Mapping) for row in markets):
            raise DataSourceError("iddaa.com event detail market listesi geçersiz.")
        return dict(data)

    def get_live_results(self, sport_id: int, day: date | str) -> dict[str, dict[str, Any]]:
        """Read iddaa's score feed; caller must still verify event ID and final status."""
        if isinstance(sport_id, bool) or sport_id not in {1, 2}:
            raise DataValidationError("iddaa.com sport_id yalnızca 1 (futbol) veya 2 (basketbol) olabilir.")
        if isinstance(day, datetime):
            if day.tzinfo is None or day.utcoffset() is None:
                raise DataValidationError("iddaa sonuç günü için datetime saat dilimli olmalıdır.")
            day_value = day.astimezone(timezone(timedelta(hours=3))).date().isoformat()
        elif isinstance(day, date):
            day_value = day.isoformat()
        elif isinstance(day, str):
            try:
                day_value = date.fromisoformat(day).isoformat()
            except ValueError as exc:
                raise DataValidationError("iddaa sonuç günü YYYY-MM-DD olmalıdır.") from exc
        else:
            raise DataValidationError("iddaa sonuç günü date veya ISO metin olmalıdır.")
        payload = self._get_url(
            "https://statisticsv2.iddaa.com/live-results",
            {"sportId": sport_id, "date": day_value},
            endpoint=f"iddaa.com live-results sport_id={sport_id} date={day_value}",
        )
        data = payload.get("data")
        results = data.get("sc") if isinstance(data, Mapping) else None
        if not isinstance(results, Mapping):
            raise DataSourceError("iddaa.com live-results data.sc nesnesi geçersiz.")
        clean: dict[str, dict[str, Any]] = {}
        for event_id, row in results.items():
            if not isinstance(event_id, (str, int)) or isinstance(event_id, bool):
                continue
            if not isinstance(row, Mapping):
                continue
            clean[str(event_id)] = dict(row)
        return clean

    def list_competitions(self) -> list[dict[str, Any]]:
        payload = self._get("competitions")
        rows = payload.get("data")
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise DataSourceError("iddaa.com competitions listesi geçersiz.")
        return rows


class IddaaComOddsProvider:
    """Strictly joins direct iddaa.com event prices to SportScore fixture identities."""

    KICKOFF_TOLERANCE = timedelta(minutes=5)
    MAX_SNAPSHOT_AGE = timedelta(minutes=15)
    SPORT_IDS = {"football": 1, "basketball": 2}
    SUPPORTED_MARKET_TYPES = {
        "football": frozenset({
            (1, 1), (2, 101), (2, 89), (2, 92),
            (2, 4), (2, 603), (2, 604), (2, 91),
        }),
        "basketball": frozenset({(1, 2), (2, 113), (2, 114)}),
    }
    DEFAULT_LEAGUE_ALIASES = {
        # Exact competition labels observed in the live iddaa.com catalogue.
        "Saudi Arabia Division 1": "Suudi Arabistan 1. Lig",
        "Jordan Pro League": "Ürdün Pro Ligi",
        "UAE Gulf League": "Birleşik Arap Emirlikleri Gulf Ligi",
        "NBA": "ABD Amerika Basketbol Ligi",
        # Exact same-kickoff event pairs confirmed by the live join probe.
        "English Premier League": "İngiltere Premier Lig",
        "Turkish Super League": "Türkiye Süper Lig",
        "Portuguese Primeria Liga": "Portekiz Premier Lig",
        "EA SPORTS FC Supercup": "İtalya Süper Kupa",
        "Spanish La Liga": "İspanya La Liga",
        "Spanish Segunda Division": "İspanya La Liga 2",
        "National Basketball Association": "ABD Amerika Basketbol Ligi",
        "Turkish First League": "Türkiye 1. Lig",
        # Live-observed exact competition label from the iddaa.com event catalogue.
        "Japanese Emperor's Cup": "Japonya İmparatorluk Kupası",
        "FIBA Europe Cup": "Europe Kupası",
        "Turkish Cup": "Türkiye Kupası",
        "Basketball Champions League": "Şampiyonlar Ligi",
        # Competition labels verified as exact same-team/same-kickoff pairs
        # in the 2026-12-24 iddaa.com live matching probe.
        "English Football League Championship": "İngiltere Championship",
        "Italian Serie B": "İtalya Serie B",
        "English National League": "İngiltere Ulusal Lig",
        "Iraq Stars League": "Irak Ligi",
        "Egyptian Division 2": "Mısır 2. LİG",
        "English Northern Premier League": "Amatör İngiltere Kuzey Ligi",
        "English Isthmian Premier League": "İngiltere Isthmian Ligi",
        "Ligue Nationale de Basket Pro A": "Fransa Pro A",
        "Basketball Bundesliga": "Almanya Basketbol Ligi",
        # Additional exact same-kickoff MBS=1 fixtures verified by the 2026-12-24 live probe.
        "Indonesian Super League": "Endonezya 1. Lig",
        "Belgian Pro League": "Belçika Pro Lig",
        "Scottish Premiership": "İskoçya Premier Ligi",
        # Exact team-pair and kickoff matches observed in the 2026-12-24
        # provider audit; only competition labels differ.
        "Liga Portugal 2": "Portekiz 2. Lig",
        "Australia A-League": "Avustralya A-Ligi",
        "ENG National League North": "İngiltere Amatör Konferans Ligi Kuzey",
        # Exact same-team/same-kickoff competition pairs from the 2026-12-25
        # iddaa.com audit. These aliases only normalize league labels; the
        # full team pair and five-minute kickoff gate remains mandatory.
        "Algerian Ligue Professionnelle 1": "Cezayir 1. Lig",
        "B.League One": "Japonya B2.Ligi",
        "Chinese Basketball Association": "Çin CBA",
        "Thai League 1": "Tayland 1.Lig",
        # Exact same-team/same-kickoff IDDAA/SportScore pair in the 2026-12-26 live audit.
        "Thai League 2": "Tayland 2.Lig",
        "Bahrain Premier League": "Bahreyn Premier Lig",
        # Exact competition labels observed in the 2026-12-29 live mismatch audit.
        "English Football League One": "İngiltere 1. Lig",
        "English Football League Two": "İngiltere 2. Lig",
        "Welsh Premier League": "Galler Premier Lig",
        "Australia W-League": "Avustralya Kadınlar A Lig",
        "Zambia Super League": "Zambiya Süper Lig",
        "Zambiya Süper Lig, Grup A": "Zambiya Süper Lig",
        "Zambiya Süper Lig, Grup B": "Zambiya Süper Lig",
        "Oman Professional League": "Umman Ligi",
        "Jordan Premier League": "Ürdün Pro Ligi",
        "Jamaica Premier League": "Jamaika Premier Lig",
        # Exact same-kickoff fixture pairs from the 2026-12-30 direct iddaa audit.
        "Northern Ireland Football League Championship": "Kuzey İrlanda Championship 1",
        "Portuguese Primeira Liga": "Portekiz Premier Lig",
        "Egyptian Scores Cup": "Mısır Kupası",
        "Rwanda National League": "Ruanda Ulusal Lig",
        "Uganda Premier League": "Uganda Premier Ligi",
        "Tanzania Premier League": "Tanzanya Premier Lig",
        # Additional exact competition pairs from the 2026-12-29 direct-feed audit.
        "Costa Rica Primera Division": "Kosta Rika Primera Lig",
        "Kosta Rika Primera Lig,Açılış,Büyük Final": "Kosta Rika Primera Lig",
        "East Asia Super League": "Doğu Asya Süper Ligi",
        "Doğu Asya Süper Ligi, C Grubu": "Doğu Asya Süper Ligi",
        "The Botola Pro": "Fas Premier Ligi",
        "Algerian Ligue Professionnelle 2": "Cezayir 2.Lig, Merkez-Batı",
        "Cezayir 2.Lig, Merkez-Batı": "Cezayir 2.Lig, Merkez-Batı",
        "Saudi Professional League": "Suudi Arabistan Pro Lig",
        "United Arab Emirates Adnoc Pro-League": "Birleşik Arap Emirlikleri Gulf Ligi",
        "Egyptian Scores Cup": "Mısır Kupası",
        # Exact same-team/same-kickoff competition labels from the 2026-12-31
        # live reconciliation audit. Team and kickoff identity checks remain
        # mandatory after this league-label normalization.
        "Italian Serie C": "İtalya Serie C",
        "Welsh Cymru Championship": "Galler Championship",
        "Spanish Primera División RFEF": "İspanya Primera RFEF",
        "Saudi Arabia Division 2": "Suudi Arabistan Second Division, Group A",
        "Spanish Segunda División RFEF": "İspanya Segunda RFEF",
        "Chinese Hong Kong Premier League": "Hong Kong Premier Lig",
        "British Super League Basketball": "İngiltere SLB",
    }
    # Alias keys are (iddaa.com competition, iddaa.com team) pairs. This
    # prevents common club names from being rewritten in unrelated leagues.
    DEFAULT_SCOPED_TEAM_ALIASES = {
        ("İtalya Süper Kupa", "Inter"): "Inter Milan",
        ("Portekiz Premier Lig", "Sporting Lizbon"): "Sporting CP",
        ("Portekiz Premier Lig", "Estoril Praia"): "Estoril",
        ("Portekiz Premier Lig", "Braga"): "Sporting Braga",
        ("Portekiz Premier Lig", "Porto"): "FC Porto",
        ("Portekiz Premier Lig", "Famalicao"): "FC Famalicao",
        ("Portekiz Premier Lig", "A. de Viseu"): "Viseu",
        ("İspanya La Liga", "Athletic Bilbao"): "Athletic Club",
        ("İspanya La Liga 2", "Club Deportivo Eldense"): "Eldense",
        # Exact same-time MBS fixtures from the 2027-01-01 iddaa/SportScore audit:
        # the opposite team and competition match uniquely at the same kickoff.
        ("İspanya Primera RFEF", "Murcia"): "Real Murcia",
        ("İspanya Primera RFEF", "Lugo"): "CD Lugo",
        ("Hong Kong Premier Lig", "LEE Man Warriors FC"): "Lee Man",
        ("ABD Amerika Basketbol Ligi", "Cleveland"): "Cleveland Cavaliers",
        ("ABD Amerika Basketbol Ligi", "New York"): "New York Knicks",
        ("ABD Amerika Basketbol Ligi", "Charlotte"): "Charlotte Hornets",
        ("ABD Amerika Basketbol Ligi", "Philadelphia"): "Philadelphia 76ers",
        ("ABD Amerika Basketbol Ligi", "Orlando"): "Orlando Magic",
        ("ABD Amerika Basketbol Ligi", "Sacramento"): "Sacramento Kings",
        ("Euroleague", "Bayern Münih"): "Bayern Munchen",
        ("Euroleague", "Olympiacos"): "Olympiacos Piraeus B.C.",
        ("Euroleague", "Asvel Villeurbanne"): "Lyon-Villeurbanne",
        ("Euroleague", "Valencia Basket"): "Valencia",
        ("Türkiye 1. Lig", "Manisa FK"): "Manisa Futbol Kulübü",
        ("Türkiye 1. Lig", "Sarıyer"): "Sariyer",
        # Exact event pairs confirmed by the 2026-12-22 live mismatch report.
        ("Euroleague", "Beşiktaş"): "Besiktas",
        ("Euroleague", "Fenerbahçe"): "Fenerbahçe Tarfin",
        ("Euroleague", "Hap Tel Aviv"): "Hapoel Tel Aviv",
        ("Euroleague", "Partizan"): "Partizan Mozzart Bet Beograd",
        ("ABD Amerika Basketbol Ligi", "Washington"): "Washington Wizards",
        ("ABD Amerika Basketbol Ligi", "Toronto"): "Toronto Raptors",
        ("ABD Amerika Basketbol Ligi", "Atlanta"): "Atlanta Hawks",
        ("ABD Amerika Basketbol Ligi", "Detroit"): "Detroit Pistons",
        ("ABD Amerika Basketbol Ligi", "Miami"): "Miami Heat",
        ("ABD Amerika Basketbol Ligi", "Chicago"): "Chicago Bulls",
        # Exact NBA short names observed in the 2026-12-23 live iddaa feed.
        ("ABD Amerika Basketbol Ligi", "Milwaukee"): "Milwaukee Bucks",
        ("ABD Amerika Basketbol Ligi", "Minnesota"): "Minnesota Timberwolves",
        ("ABD Amerika Basketbol Ligi", "Memphis"): "Memphis Grizzlies",
        # Canonical names confirmed in exact same-kickoff NBA candidates and
        # SportScore team pages from the 2026-12-23 live probe.
        ("ABD Amerika Basketbol Ligi", "LA Clippers"): "Los Angeles Clippers",
        ("ABD Amerika Basketbol Ligi", "Golden State"): "Golden State Warriors",
        ("ABD Amerika Basketbol Ligi", "LA Lakers"): "Los Angeles Lakers",
        ("ABD Amerika Basketbol Ligi", "Denver"): "Denver Nuggets",
        ("ABD Amerika Basketbol Ligi", "Dallas"): "Dallas Mavericks",
        ("ABD Amerika Basketbol Ligi", "Boston"): "Boston Celtics",
        ("ABD Amerika Basketbol Ligi", "Portland"): "Portland Trail Blazers",
        ("ABD Amerika Basketbol Ligi", "Brooklyn"): "Brooklyn Nets",
        ("ABD Amerika Basketbol Ligi", "San Antonio"): "San Antonio Spurs",
        ("ABD Amerika Basketbol Ligi", "Phoenix"): "Phoenix Suns",
        # Turkish Cup identities cross-checked against the exact opposing
        # team, competition and kickoff in the live fixture catalogue. 1461
        # Trabzon previously competed as Hekimoğlu Trabzon; Muşspor is the
        # SportScore transliteration of Muş Spor Kulübü.
        ("Türkiye Kupası", "1461 Trabzon FK"): "Hekimoglu Trabzon",
        ("Türkiye Kupası", "Muş Spor Kulübü"): "Musspor",
        # Exact same-time Turkish Cup fixture identities confirmed on SportScore.
        ("Türkiye Kupası", "Fatih Karagümrük"): "Karagumruk",
        ("Türkiye Kupası", "Rizespor"): "Caykur Rizespor",
        # Exact EuroLeague event pair names confirmed by the live fixture feed.
        ("Euroleague", "BC Dubai"): "Dubai",
        ("Euroleague", "Panathinaikos"): "Panathinaikos AKTOR B.C.",
        ("Euroleague", "Kızıl Yıldız"): "Crvena Zvezda Belgrade",
        ("Euroleague", "Baskonia"): "Baskonia Vitoria",
        # Official SportScore names observed in EuroCup search/fixture pages.
        ("Eurocup", "BC Siauliai"): "Siauliai",
        ("Eurocup", "Türk Telekom"): "Turk Telekom",
        ("Eurocup", "Tofaş"): "Tofas Spor Kulübü",
        ("Eurocup", "Tenerife"): "Isla De Tenerife Canarias",
        ("Eurocup", "Frankfurt"): "Skyliners Frankfurt",
        ("Eurocup", "U-BT Cluj-Napoca"): "U-Mobitelco BT Cluj Napoca",
        # Basketball Champions League display-name variation.
        ("Şampiyonlar Ligi", "Galatasaray"): "Galatasaray MCT Technic",
        # Japanese Emperor's Cup names observed together with exact kickoff/league candidates.
        ("Japonya İmparatorluk Kupası", "Shimizu"): "Shimizu S-Pulse",
        ("Japonya İmparatorluk Kupası", "Kashima"): "Kashima Antlers",
        ("Japonya İmparatorluk Kupası", "FC Machida Zelvia"): "Machida Zelvia",
        ("Japonya İmparatorluk Kupası", "Kashiwa"): "Kashiwa Reysol",
        ("Japonya İmparatorluk Kupası", "Yokohama"): "Yokohama FC",
        ("Japonya İmparatorluk Kupası", "Yokohama Marinos"): "Yokohama F. Marinos",
        # Turkish Cup aliases grounded in same-competition, same-kickoff
        # SportScore candidates from the 2026-12-24 live matching probe.
        ("Türkiye Kupası", "Ankara Keçiörengücü"): "Ankara Keciorengucu",
        ("Türkiye Kupası", "Sebat Spor Kulübü"): "Sebat Genclikspor",
        ("Türkiye Kupası", "Beşiktaş"): "Besiktas JK",
        ("Türkiye Kupası", "Eskişehirspor"): "Eskisehirspor",
        ("Türkiye Kupası", "Gaziantep FK"): "Gaziantep Futbol Kulübü",
        ("Türkiye Kupası", "Çorum FK"): "Corum Belediyespor",
        ("Türkiye Kupası", "Balıkesirspor"): "Balikesirspor",
        ("Türkiye Kupası", "Göztepe"): "Goztepe",
        ("İngiltere Premier Lig", "Coventry"): "Coventry City",
        # Team-name pairs verified against exact MBS=1 event IDs and kickoff times.
        ("Endonezya 1. Lig", "Pusamania Borneo"): "Borneo FC",
        ("Endonezya 1. Lig", "Madura Utd."): "Madura United",
        ("Endonezya 1. Lig", "Bali United FC"): "Bali United",
        ("Endonezya 1. Lig", "Persebaya"): "Persebaya Surabaya",
        ("Endonezya 1. Lig", "Persija Jakarta"): "Persatuan Sepakbola Indonesia Jakarta",
        ("Endonezya 1. Lig", "Dewa United"): "Dewa United FC",
        ("Endonezya 1. Lig", "Persijap Jepara"): "Persatuan Sepakbola Indonesia Jepara",
        ("Endonezya 1. Lig", "PSM Makassar"): "Persatuan Sepakbola Makassar",
        ("İngiltere Isthmian Ligi", "Albans City"): "St Albans City",
        ("Belçika Pro Lig", "Charleroi"): "RC Sporting Charleroi",
        ("Fransa Pro A", "Nanterre 92"): "Nanterre",
        ("Fransa Pro A", "Dijon Basket"): "Dijon",
        ("Belçika Pro Lig", "St. Truidense"): "Sint-Truidense",
        ("Belçika Pro Lig", "KRC Genk"): "Racing Genk",
        ("Belçika Pro Lig", "Lommel SK"): "KVSK Lommel",
        ("İskoçya Premier Ligi", "Hearts"): "Heart of Midlothian F.C.",
        ("İskoçya Premier Ligi", "Hibernian"): "Hibernian F.C.",
        # Exact SportScore team-search candidates observed in the 2026-12-24
        # iddaa MBS=1 matching audit. Competition-scoped to avoid cross-league
        # collisions; unresolved clubs remain intentionally unmatched.
        ("İngiltere Championship", "Wolverhampton"): "Wolverhampton Wanderers",
        ("İngiltere Championship", "West Bromwich"): "West Bromwich Albion",
        ("İngiltere Championship", "West Ham"): "West Ham United",
        ("İngiltere Championship", "Charlton"): "Charlton Athletic",
        ("İngiltere Championship", "Birmingham"): "Birmingham City",
        ("İngiltere Premier Lig", "Brighton"): "Brighton Hove Albion",
        # Further one-to-one MBS=1 pairs confirmed by exact league and kickoff in the 2026-12-24 probe.
        ("İngiltere Championship", "Bolton"): "Bolton Wanderers",
        ("İtalya Serie B", "FC Sudtirol"): "SudTirol",
        ("İtalya Serie B", "Carrarese Calcio 1908"): "Carrarese",
        ("İtalya Serie B", "SS Arezzo"): "Arezzo",
        ("İtalya Serie B", "LR Vicenza Virtus"): "Vicenza",
        ("İtalya Serie B", "Mantova 1911"): "Mantova",
        ("İtalya Serie B", "Virtus Entella"): "ACD Virtus Entella",
        ("İtalya Serie B", "US Palermo"): "Palermo",
        ("İtalya Serie B", "Modena FC"): "Modena",
        ("İtalya Serie B", "US Catanzaro 1929"): "Catanzaro",
        # Exact iddaa.com MBS=1 event pairs verified against the same
        # SportScore competition and kickoff in the 2026-12-25 live audit.
        ("Portekiz 2. Lig", "Chaves"): "GD Chaves",
        ("Portekiz 2. Lig", "Torreense"): "SCU Torreense",
        ("Avustralya A-Ligi", "Adelaide Utd"): "Adelaide United",
        ("Avustralya A-Ligi", "C Mariners"): "Central Coast Mariners",
        ("Avustralya A-Ligi", "Melbourne City FC"): "Melbourne City",
        ("Avustralya A-Ligi", "Western Sydney Wanderers"): "Western Sydney Wanderers FC",
        ("Avustralya A-Ligi", "Newcastle United Jets"): "Newcastle Jets",
        ("Irak Ligi", "AL Minaa"): "Al-Mina'a SC",
        ("Irak Ligi", "AL Julan"): "Al Jolan SC",
        ("Tayland 1.Lig", "Sukhothai FC"): "Sukhothai",
        ("Bahreyn Premier Lig", "Al Najma"): "Najma Manama",
        # Exact team-pair, competition and kickoff aliases from the 2026-12-26
        # direct iddaa.com audit. Each mapping is scoped to its source competition.
        ("Tayland 1.Lig", "Chiangrai Ut"): "Chiangrai United",
        ("Tayland 1.Lig", "Prachuap FC"): "PT Prachuap FC",
        ("Tayland 1.Lig", "Ayutthaya Ut"): "Ayutthaya United",
        ("Tayland 1.Lig", "Uthai Thani FC"): "Uthai Thani Forest",
        ("Tayland 1.Lig", "BG Pathum United FC"): "BG Pathum United",
        ("Tayland 1.Lig", "Lamphun Warrior"): "Lamphun Warriors",
        ("Tayland 1.Lig", "Sisaket United FC"): "Sisaket United",
        ("Tayland 1.Lig", "Pattani FC"): "Pattani",
        ("Tayland 1.Lig", "Ratchaburi"): "Ratchaburi FC",
        ("Çin CBA", "Shanxi Loongs"): "Shanxi Loongs Fenjiu",
        ("Fransa Pro A", "Sluc Nancy Basket"): "Nancy",
        ("Almanya Basketbol Ligi", "Braunschweig"): "Basketball Braunschweig",
        ("Endonezya 1. Lig", "Garuda Yaksa"): "Garudayaksa FC",
        ("Endonezya 1. Lig", "Farmel FC"): "Adhyaksa FC Banten",
        ("Irak Ligi", "AL Zawraa"): "Al Zawraa SC",
        ("Irak Ligi", "Karbalaa"): "Karbala'a",
        ("Irak Ligi", "Gas Alshimal"): "Ghaz Al Shamal",
        ("Irak Ligi", "AL Naft"): "Al-Naft SC",
        ("Irak Ligi", "AL Shorta Baghdad"): "Al Shorta",
        ("İngiltere Ulusal Lig", "Aldershot"): "Aldershot Town",
        ("İngiltere Isthmian Ligi", "Aveley FC"): "Aveley",
        ("İngiltere Isthmian Ligi", "Cheshunt FC"): "Cheshunt",
        ("İngiltere Isthmian Ligi", "Maldon & Tiptree FC"): "Maldon Tiptree",
        ("İngiltere Isthmian Ligi", "AFC Whyteleafe"): "Whyteleafe",
        ("İngiltere Isthmian Ligi", "Carshalton"): "Carshalton Athletic FC",
        ("İngiltere Isthmian Ligi", "Welling Utd"): "Welling United",
        ("İngiltere Isthmian Ligi", "Dulwich"): "Dulwich Hamlet",
        ("İngiltere Isthmian Ligi", "Three Bridges"): "Three Bridges FC",
        ("İngiltere Isthmian Ligi", "Burgess Hill"): "Burgess Hill Town",
        ("İngiltere Isthmian Ligi", "Wingate&Finc"): "Wingate  Finchley",
        ("Mısır 2. LİG", "Mega Sport Belqas"): "Belqas",
        ("Mısır 2. LİG", "El Mansurah"): "El Mansoura",
        ("Mısır 2. LİG", "El Daklyeh"): "El Dakhlia SC",
        ("Mısır 2. LİG", "Dayrout"): "Dayrot",
        ("Mısır 2. LİG", "EL Terasanah"): "Tersana SC",
        ("Mısır 2. LİG", "Farco FC"): "Pharco",
        ("Fransa Pro A", "Boulazac Dord"): "Boulazac",
        ("Fransa Pro A", "Asvel Villeurbanne"): "Lyon-Villeurbanne",
        ("Fransa Pro A", "Roanne Chorale"): "Chorale Roanne",
        ("Fransa Pro A", "Elan Chalon"): "Chalon/Saône",
        ("Fransa Pro A", "Gravelines"): "Gravelines-Dunkerque",
        ("Fransa Pro A", "Pau Orthez"): "ÉB Pau-Orthez",
        ("Almanya Basketbol Ligi", "Telekom Bonn"): "Telekom Baskets Bonn",
        ("Almanya Basketbol Ligi", "Mitteldeutscher"): "Mitteldeutscher BC",
        ("Almanya Basketbol Ligi", "Niners Chemnitz"): "Chemcats Chemnitz",
        ("Almanya Basketbol Ligi", "Bayern Münih"): "Bayern Munchen",
        # Exact pairs from the 2026-12-27 live audit. These aliases are scoped
        # to the iddaa competition and still require exact league + kickoff joins.
        ("Suudi Arabistan 1. Lig", "AL Tai"): "Al-Tai",
        ("Suudi Arabistan 1. Lig", "AL Jandal"): "Al-Jandal",
        ("Suudi Arabistan 1. Lig", "AL Ula"): "Al Ula FC",
        ("Suudi Arabistan 1. Lig", "AL Anwar"): "Al-Anwar Club",
        ("Suudi Arabistan 1. Lig", "AL Raed FC"): "Al-Raed SFC",
        ("İngiltere Ulusal Lig", "Scunthorpe"): "Scunthorpe United",
        ("İngiltere Ulusal Lig", "Carlisle"): "Carlisle United",
        ("İngiltere Ulusal Lig", "Hartlepool"): "Hartlepool United",
        ("İngiltere Ulusal Lig", "Southend"): "Southend United",
        ("İngiltere Amatör Konferans Ligi Kuzey", "Hednesford"): "Hednesford Town",
        ("İngiltere Amatör Konferans Ligi Kuzey", "Chorley"): "Chorley FC",
        ("İngiltere Amatör Konferans Ligi Kuzey", "Telford United"): "AFC Telford United",
        ("İngiltere Amatör Konferans Ligi Kuzey", "Macclesfield FC"): "Macclesfield Town",
        ("Portekiz 2. Lig", "Sporting Farense"): "SC Farense",
        ("Portekiz 2. Lig", "Portimonense"): "Portimonense SC",
        ("Çin CBA", "Sichuan Blue Whales"): "Sichuan Jinqiang Blue Whales",
        ("Çin CBA", "Beijing Ducks"): "Beijing Shougang Ducks",
        # Exact one-to-one team names confirmed by same-competition,
        # same-kickoff candidates and exact team-search results in the 2026-12-29 audit.
        ("İngiltere 1. Lig", "Cambridge"): "Cambridge United",
        ("İngiltere 1. Lig", "Doncaster"): "Doncaster Rovers",
        ("İngiltere 1. Lig", "Stockport"): "Stockport County",
        ("İngiltere 1. Lig", "Huddersfield"): "Huddersfield Town",
        ("İngiltere 1. Lig", "Plymouth"): "Plymouth Argyle",
        ("İngiltere 1. Lig", "MK Dons"): "Milton Keynes Dons",
        ("İngiltere Championship", "West Bromwich"): "West Bromwich Albion",
        ("İngiltere Championship", "Preston"): "Preston North End",
        ("İngiltere 2. Lig", "Oldham"): "Oldham Athletic",
        ("İngiltere 2. Lig", "Accrington"): "Accrington Stanley",
        ("İngiltere 2. Lig", "Rotherham"): "Rotherham United",
        ("Mısır 2. LİG", "Kahrabaa Ismailia"): "Kahraba Ismailia",
        ("Mısır 2. LİG", "La Viena FC"): "La Viena",
        ("Mısır 2. LİG", "Baladiyyat AL Mehalla"): "Baladiyat El Mahalla",
        ("Suudi Arabistan 1. Lig", "Damac FC"): "Damac",
        ("Suudi Arabistan 1. Lig", "AL Jabalain FC"): "Al-Jabalain",
        ("Suudi Arabistan 1. Lig", "AL Saqer FC"): "Al-Saqer",
        ("Suudi Arabistan 1. Lig", "Hajer FC Al-Hasa"): "Hajer",
        ("Irak Ligi", "AL Nafit Maysan"): "Naft Missan",
        ("Irak Ligi", "AL Gharaf"): "Al Gharraf",
        ("İskoçya Premier Ligi", "St Mirren"): "St Mirren F.C.",
        ("Kuzey İrlanda Premiership", "Ballymena U"): "Ballymena United FC",
        ("Kuzey İrlanda Premiership", "Crusaders FC"): "Crusaders",
        ("Kuzey İrlanda Premiership", "Limavady United FC"): "Limavady United",
        ("Galler Premier Lig", "TNS"): "The New Saints",
        ("Galler Premier Lig", "Holywell Town"): "Holywell",
        ("Galler Premier Lig", "Cardiff Metropolitan"): "Cardiff Metropolitan University",
        ("Galler Premier Lig", "Barry Town"): "Barry Town United",
        ("Avustralya Kadınlar A Lig", "Central Coast Marin. (K)"): "Central Coast Mariners Women",
        ("Avustralya Kadınlar A Lig", "Melbourne City FC (K)"): "Melbourne City Women",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "AL Wahda FC"): "Al Wahda(UAE)",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Hatta SC"): "Hatta",
        ("Umman Ligi", "Al Seeb"): "Al-Seeb",
        ("Umman Ligi", "Al Nahda"): "Al Nahda SC",
        ("Umman Ligi", "Fanja"): "Fanja SC",
        ("Tayland 1.Lig", "Buriram United FC"): "Buriram United",
        ("Portekiz Premier Lig", "Alverca FC"): "Alverca",
        # Further exact pairs confirmed by same-competition/same-kickoff diagnostics.
        ("Portekiz 2. Lig", "CD Feirense"): "Feirense",
        ("Portekiz 2. Lig", "Benfica B"): "SL Benfica B",
        ("Portekiz 2. Lig", "Sporting Lisbon B"): "Sporting CP B",
        ("Irak Ligi", "Zakho FC"): "Zakho SC",
        ("Suudi Arabistan 1. Lig", "AL Adalh FC"): "Al-Adalah",
        ("Suudi Arabistan 1. Lig", "Al-Zlfe"): "Al Zulfi",
        ("Mısır 2. LİG", "Haras Hodood"): "Haras El Hodood",
        ("Japonya B.Ligi", "Shinsh Brave"): "Shinshu Brave Warriors",
        ("Japonya B.Ligi", "Brave Thunders Kawasaki"): "Kawasaki Brave Thunders",
        ("Japonya B.Ligi", "Diamond Dolphins"): "Nagoya Diamond Dolphins",
        ("Japonya B.Ligi", "Sh. Susanoo"): "Shimane Susanoo Magic",
        ("Japonya B.Ligi", "Toyama Grous"): "Toyama Grouses",
        ("Çin CBA", "Nanjing Monkey King"): "Nanjing Monkey Kings",
        ("Eurocup", "Neptunas K"): "Neptunas Klaipeda",
        ("Suudi Arabistan Pro Lig", "AL Khlood"): "Al Kholood",
        ("Suudi Arabistan Pro Lig", "AL Hazem FC"): "Al Hazem",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "AL Ittihad Kalba"): "Ittihad Kalba FC",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Shabab AL Ahli Dubai Club"): "Shabab Al Ahli",
        ("Umman Ligi", "Al Seeb"): "Al Seeb SC",
        ("Umman Ligi", "Sohar"): "Sohar SC",
        ("Umman Ligi", "Saham"): "Saham SC",
        ("Umman Ligi", "Oman FC"): "Oman Club",
        ("Umman Ligi", "Ibri"): "Ibri SCC",
        ("Ürdün Pro Ligi", "AL Faisaly"): "Al-Faisaly Amman",
        ("Galler Premier Lig", "Trefelin FC"): "Trefelin BGC",
        ("Fas Premier Ligi", "R Casablanca"): "Raja Club Athletic",
        # Exact live pairs recovered after canonicalizing both competition labels.
        ("Mısır Kupası", "Zamalek"): "Zamalek SC",
        ("Mısır Kupası", "Enppi Club"): "Enppi",
        ("Irak Ligi", "Al-Garaf"): "Al Gharraf",
        ("Suudi Arabistan Pro Lig", "AL Ettifaq FC"): "Al Ettifaq",
        ("Suudi Arabistan Pro Lig", "AL Fayha FC"): "Al Fayha",
        ("Suudi Arabistan Pro Lig", "AL Ittihad"): "Al Ittihad",
        ("Suudi Arabistan Pro Lig", "AL Taawoun FC"): "Al Taawoun",
        ("Avustralya Kadınlar A Lig", "Brisbane Roar FC (K)"): "Brisbane Roar Women",
        ("Avustralya Kadınlar A Lig", "Perth Glory (K)"): "Perth Glory Women",
        ("Fas Premier Ligi", "Wydad"): "Wydad Casablanca",
        ("Fas Premier Ligi", "AS Far Rabat"): "AS FAR Rabat",
        ("Cezayir 2.Lig, Merkez-Batı", "USM EL Harrach"): "Harrach",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "AL Jazira (UAE)"): "Al-Jazira(UAE)",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "FC Baniyas"): "Baniyas Club",
        # Same-team, same-competition and same-kickoff aliases confirmed by
        # the 2026-12-30 direct iddaa/SportScore mismatch diagnostics.
        ("Ürdün Pro Ligi", "Doqarah FC"): "Dogra FC",
        ("Ürdün Pro Ligi", "Ramtha SC"): "Al-Ramtha SC",
        ("Jamaika Premier Lig", "Arnett Gardens FC"): "Arnett Gardens",
        ("Jamaika Premier Lig", "Montego Bay United"): "Montego Bay Utd",
        ("Jamaika Premier Lig", "Mount Pleasant FC"): "Mount Pleasant FA",
        ("Kuzey İrlanda Championship 1", "Ards"): "Ards FC",
        ("Kuzey İrlanda Championship 1", "Ballinamallard United FC"): "Ballinamallard United",
        ("Kuzey İrlanda Championship 1", "Strabane Athletic FC"): "Strabane Athletic",
        ("Kuzey İrlanda Championship 1", "Warrenpoint"): "Warrenpoint Town",
        ("Portekiz 2. Lig", "Lusitania"): "Lusitania FC",
        ("Mısır Kupası", "National Bank of Egypt SC"): "Bank El Ahly",
        ("Fas Premier Ligi", "Hassan Jdidi"): "DHJ Difaa Hassani Jadidi",
        ("Fas Premier Ligi", "Mas Maghrib A Fes"): "Maghreb Fez",
        ("Fas Premier Ligi", "RSB Berkane"): "Renaissance de Berkane",
        # Senior-team names confirmed in the 2026-12-30 SportScore search
        # candidates. Competition scoping prevents clashes with women/reserve
        # teams and other clubs sharing short names.
        ("İskoçya Premier Ligi", "Rangers"): "Rangers F.C.",
        ("İskoçya Premier Ligi", "Dundee"): "Dundee F.C.",
        ("İskoçya Premier Ligi", "Dundee Utd"): "Dundee United",
        ("İskoçya Premier Ligi", "St Johnstone"): "St Johnstone F.C.",
        ("İskoçya Premier Ligi", "Aberdeen"): "Aberdeen F.C.",
        ("İskoçya Premier Ligi", "Motherwell"): "Motherwell F.C.",
        ("İskoçya Premier Ligi", "Kilmarnock"): "Kilmarnock F.C.",
        ("İskoçya Premier Ligi", "Celtic"): "Celtic FC",
        ("Kuzey İrlanda Premiership", "Glentoran"): "Glentoran FC",
        ("Kuzey İrlanda Premiership", "Carrick Rang"): "Carrick Rangers FC",
        # Exact, unique first-team candidates returned by SportScore in the
        # 2026-12-31 iddaa matching audit. These aliases are competition-scoped;
        # youth, reserve, women's and unresolved/ambiguous candidates are omitted.
        ("İngiltere Premier Lig", "Tottenham"): "Tottenham Hotspur",
        ("İngiltere 2. Lig", "Northampton"): "Northampton Town",
        ("İspanya La Liga 2", "Mallorca"): "RCD Mallorca",
        ("İspanya La Liga 2", "S.Gijon"): "Sporting Gijon",
        ("İspanya La Liga 2", "Las Palmas"): "UD Las Palmas",
        ("Suudi Arabistan Pro Lig", "Abha Club"): "Abha",
        ("Suudi Arabistan Pro Lig", "AL Fateh SC"): "Al Fateh",
        ("İtalya Serie A", "AC Monza"): "Monza",
        ("Fransa Ligue 2", "Nantes"): "FC Nantes",
        ("Fransa Ligue 2", "Rodez AF"): "Rodez Aveyron",
        ("Fransa Ligue 2", "Red Star FC"): "Red Star FC 93",
        ("Fransa Ligue 1", "Monaco"): "AS Monaco",
        ("Fransa Ligue 1", "Nice"): "OGC Nice",
        ("İngiltere 2. Lig", "Fleetwood"): "Fleetwood Town",
        ("İngiltere 2. Lig", "Tranmere"): "Tranmere Rovers",
        ("İngiltere 2. Lig", "Colchester"): "Colchester United",
        ("İngiltere 2. Lig", "Shrewsbury"): "Shrewsbury Town",
        ("İngiltere 2. Lig", "Newport"): "Newport County",
        ("İngiltere 1. Lig", "Wycombe"): "Wycombe Wanderers",
        ("İngiltere 1. Lig", "Oxford"): "Oxford United",
        ("İngiltere 1. Lig", "Bradford"): "Bradford City",
        ("İngiltere 1. Lig", "Wimbledon"): "AFC Wimbledon",
        ("İngiltere 1. Lig", "Peterborough"): "Peterborough United",
        ("Fransa Ligue 2", "Pau"): "Pau FC",
        ("İngiltere Premier Lig", "Bournemouth"): "Bournemouth AFC",
        ("İspanya La Liga", "Valencia"): "Valencia CF",
        ("İspanya La Liga", "Santander"): "Racing Santander",
        ("Kuzey İrlanda Premiership", "Portadown FC"): "Portadown",
        ("İspanya La Liga 2", "Cadiz"): "Cadiz CF",
        ("İspanya La Liga 2", "Albacete"): "Albacete Balompié SAD",
        ("İspanya La Liga", "Villarreal"): "Villarreal CF",
        ("İspanya La Liga", "Sevilla"): "Sevilla FC",
        ("İspanya La Liga 2", "Granada"): "Granada CF",
        ("İspanya La Liga 2", "Girona"): "Girona FC",
        ("İspanya La Liga", "Vallecano"): "Rayo Vallecano",
        ("İspanya La Liga", "Malaga CF"): "Malaga",
        # Round-two exact senior-team candidates from the 2026-12-31
        # SportScore search audit. Every alias is restricted to its iddaa league;
        # youth, women, reserve and unresolved candidates are deliberately omitted.
        ("Katar Emir Kupası", "Al Mesaimeer"): "Al Mesaimeer Club",
        ("Katar Emir Kupası", "AL Waab"): "Al Waab SC",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Sharjah FC"): "Al-Sharjah",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Ajman Club"): "Ajman",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Al-Wasl FC"): "Al-Wasl SC",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "Al-Nasr Dubai SC"): "Al-Nasr Dubai",
        ("Birleşik Arap Emirlikleri Gulf Ligi", "AL Ain FC"): "Al-Ain FC",
        ("İspanya La Liga", "Elche"): "Elche CF",
        ("İspanya La Liga", "Espanyol"): "RCD Espanyol de Barcelona",
        ("İspanya La Liga", "Osasuna"): "CA Osasuna",
        ("Mısır Premier Lig", "Zamalek"): "Zamalek SC",
        ("Mısır Premier Lig", "Wadi Degla"): "Wadi Degla SC",
        ("Avustralya A-Ligi", "Wellington P"): "Wellington Phoenix",
        ("Fransa Ligue 2", "Reims"): "Stade DE Reims",
        ("Fransa Ligue 2", "Stade Laval"): "Stade Lavallois MFC",
        ("Fransa Ligue 2", "Annecy FC"): "FC Annecy",
        ("İspanya La Liga", "Celta Vigo"): "RC Celta",
        ("İspanya La Liga", "Deportivo La Coruna"): "RC Deportivo",
        ("İtalya Serie A", "Inter"): "Inter Milan",
        ("İngiltere 1. Lig", "Mansfield"): "Mansfield Town",
        ("Fransa Ligue 2", "Dunkerque"): "USL Dunkerque",
        ("Mısır Premier Lig", "Modern Sport Club"): "Modern Sport FC",
        ("Suudi Arabistan Pro Lig", "Neom SC"): "NEOM Sports Club",
        ("Fransa Ligue 1", "Brest"): "Stade Brestois 29",
    }

    # Global canonical names are used only as exact SportScore search queries.
    # The resolver still requires an exact unique team result before creating a fixture.
    DEFAULT_GLOBAL_TEAM_ALIASES = {
        "Fujian Sturgeons": "Fujian Xunxing Sturgeons",
        "Guandong Southern Tigers": "Guangdong Southern Tigers",
        "SE Melbourne Phoenix": "South East Melbourne Phoenix",
        "Samsung Thunders": "Seoul Samsung Thunders",
        "KT Sonicboom": "Suwon KT Sonicboom",
        "Goyang Orions": "Goyang Sono Skygunners",
    }

    def __init__(
        self,
        client: IddaaComClient,
        *,
        league_map: Mapping[str, str] | None = None,
        team_map: Mapping[str, str] | None = None,
        clock: Callable[[], datetime] | None = None,
    ):
        self.client = client
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.league_map = dict(self.DEFAULT_LEAGUE_ALIASES)
        self.league_map.update(league_map or {})
        self._normalized_league_map = {
            self._normalize(source): target
            for source, target in self.league_map.items()
        }
        self.team_map = {
            self._normalize(comp) + "::" + self._normalize(team): target
            for (comp, team), target in self.DEFAULT_SCOPED_TEAM_ALIASES.items()
        }
        self.team_map.update({
            self._normalize(source): target
            for source, target in self.DEFAULT_GLOBAL_TEAM_ALIASES.items()
        })
        # Explicit operator aliases may be global ("team") or scoped ("league::team")
        # and take precedence over bundled defaults.
        self.team_map.update({self._normalize(k): v for k, v in (team_map or {}).items()})

    @staticmethod
    def parse_league_map(raw: str | None) -> dict[str, str]:
        if raw is None or not raw.strip():
            return {}
        if len(raw) > 20_000:
            raise DataValidationError("IDDAA_COM_LEAGUE_MAP_JSON 20 KB sınırını aşıyor.")
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataValidationError("IDDAA_COM_LEAGUE_MAP_JSON geçerli JSON olmalıdır.") from exc
        if not isinstance(value, dict) or any(
            not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
            for k, v in value.items()
        ):
            raise DataValidationError("IDDAA_COM_LEAGUE_MAP_JSON metin->metin nesnesi olmalıdır.")
        return {k.strip(): v.strip() for k, v in value.items()}

    @staticmethod
    def parse_team_map(raw: str | None) -> dict[str, str]:
        if raw is None or not raw.strip():
            return {}
        if len(raw) > 20_000:
            raise DataValidationError("IDDAA_COM_TEAM_MAP_JSON 20 KB sınırını aşıyor.")
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataValidationError("IDDAA_COM_TEAM_MAP_JSON geçerli JSON olmalıdır.") from exc
        if not isinstance(value, dict) or any(
            not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
            for k, v in value.items()
        ):
            raise DataValidationError("IDDAA_COM_TEAM_MAP_JSON metin->metin nesnesi olmalıdır.")
        return {IddaaComOddsProvider._normalize(k): v.strip() for k, v in value.items()}

    @staticmethod
    def _normalize(value: Any) -> str:
        if not isinstance(value, str):
            return ""
        return " ".join(unicodedata.normalize("NFKC", value).casefold().split())

    @staticmethod
    def _event_kickoff(value: Any) -> datetime | None:
        """Parse iddaa epoch seconds or milliseconds without accepting invalid values."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
        stamp = float(value)
        if not math.isfinite(stamp):
            return None
        if stamp > 10_000_000_000:
            stamp /= 1000.0
        try:
            return datetime.fromtimestamp(stamp, tz=timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None

    def _normalize_competition(self, value: Any) -> str:
        """Normalize a league label after applying only explicit aliases."""
        normalized = self._normalize(value)
        target = self._normalized_league_map.get(normalized, value)
        return self._normalize(target)

    def _normalize_team(
        self, value: Any, competition: Any = None
    ) -> tuple[str, bool]:
        normalized = self._normalize(value)
        scoped_key = self._normalize_competition(competition) + "::" + normalized
        alias = self.team_map.get(scoped_key) or self.team_map.get(normalized)
        return self._normalize(alias) if alias else normalized, bool(alias)

    @staticmethod
    def _team_search_candidate_names(payload: Mapping[str, Any]) -> list[str]:
        """Return bounded team-result display names for diagnostics only."""
        names: list[str] = []
        seen: set[str] = set()

        def visit(node: Any, in_team_group: bool = False) -> None:
            if isinstance(node, list):
                for item in node:
                    visit(item, in_team_group)
                return
            if not isinstance(node, Mapping):
                return
            name = node.get("name") or node.get("title") or node.get("display_name")
            kind = str(
                node.get("type") or node.get("entity_type") or node.get("category") or ""
            ).casefold()
            url = node.get("url") or node.get("site_url") or node.get("path") or ""
            url_path = str(url).split("?", 1)[0].split("#", 1)[0].casefold()
            url_team = any(
                part in {"team", "teams"}
                for part in url_path.split("/")
            )
            is_team = in_team_group or "team" in kind or url_team
            if isinstance(name, str) and name.strip() and is_team:
                normalized = IddaaComOddsProvider._normalize(name)
                if normalized and normalized not in seen:
                    seen.add(normalized)
                    names.append(name.strip()[:100])
            for key, value in node.items():
                visit(value, in_team_group or str(key).casefold() in {"team", "teams"})

        visit(payload)
        return names[:8]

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
        text = format(number.normalize(), "f")
        if "." not in text:
            text += ".0"
        return text.replace("-", "minus_").replace(".", "_")

    @staticmethod
    def _price(value: Any) -> float | None:
        if value is None or isinstance(value, bool):
            return None
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError):
            return None
        return number if math.isfinite(number) and 1.0 < number <= 10000.0 else None

    @classmethod
    def _market_prices(cls, fixture: Fixture, event: Mapping[str, Any]) -> dict[str, float]:
        markets = event.get("m")
        if not isinstance(markets, list):
            return {}
        result: dict[str, float] = {}
        ambiguous: set[str] = set()

        for market in markets:
            if not isinstance(market, Mapping):
                continue
            market_type, subtype = market.get("t"), market.get("st")
            # bool is an int subclass in Python; provider contract codes must be
            # actual integers so True cannot silently become market type 1.
            if (
                isinstance(market_type, bool) or not isinstance(market_type, int)
                or isinstance(subtype, bool) or not isinstance(subtype, int)
            ):
                continue
            outcomes = market.get("o")
            if not isinstance(outcomes, list):
                continue
            names: dict[str, float] = {}
            duplicate = False
            for outcome in outcomes:
                if not isinstance(outcome, Mapping) or not isinstance(outcome.get("n"), str):
                    continue
                name = outcome["n"].strip()
                price = cls._price(outcome.get("odd"))
                if price is None:
                    continue
                if name in names:
                    duplicate = True
                    break
                names[name] = price
            if duplicate:
                continue

            mapped: dict[str, float] = {}
            if fixture.sport == "football" and (market_type, subtype) == (1, 1):
                if all(key in names for key in ("1", "0", "2")):
                    mapped = {"home_win": names["1"], "draw": names["0"], "away_win": names["2"]}
            elif fixture.sport == "football" and (market_type, subtype) == (2, 101):
                line = cls._line_key(market.get("sov"))
                if line and "Üst" in names and "Alt" in names:
                    mapped = {f"over_{line}": names["Üst"], f"under_{line}": names["Alt"]}
            elif fixture.sport == "football" and (market_type, subtype) == (2, 89):
                if "Var" in names and "Yok" in names:
                    mapped = {"btts_yes": names["Var"], "btts_no": names["Yok"]}
            elif fixture.sport == "football" and (market_type, subtype) == (2, 92):
                for source, target in (
                    ("1 ve 0", "double_chance_1x"),
                    ("0 ve 2", "double_chance_x2"),
                    ("1 ve 2", "double_chance_12"),
                ):
                    if source in names:
                        mapped[target] = names[source]
            elif fixture.sport == "football" and (market_type, subtype) == (2, 4):
                for name, price in names.items():
                    match = re.fullmatch(r"(\d+)\s*-\s*(\d+)\s+gol", name.casefold())
                    if match:
                        low, high = int(match.group(1)), int(match.group(2))
                        if (low, high) in {(0, 1), (2, 3), (4, 5)}:
                            mapped[f"total_goals_range_{low}_{high}"] = price
            elif fixture.sport == "football" and (market_type, subtype) in {(2, 603), (2, 604)}:
                line = cls._line_key(market.get("sov"))
                if line and "Alt" in names and "Üst" in names:
                    team = "home" if subtype == 603 else "away"
                    mapped = {
                        f"{team}_goals_under_{line}": names["Alt"],
                        f"{team}_goals_over_{line}": names["Üst"],
                    }
            elif fixture.sport == "football" and (market_type, subtype) == (2, 91):
                normalized_names = {name.casefold(): price for name, price in names.items()}
                if "tek" in normalized_names and "çift" in normalized_names:
                    mapped = {
                        "total_goals_odd": normalized_names["tek"],
                        "total_goals_even": normalized_names["çift"],
                    }
            elif fixture.sport == "basketball" and (market_type, subtype) == (1, 2):
                if "1" in names and "2" in names:
                    mapped = {"home_win": names["1"], "away_win": names["2"]}
            elif fixture.sport == "basketball" and (market_type, subtype) == (2, 113):
                line = cls._line_key(market.get("sov"))
                if line and "1" in names:
                    try:
                        home_point = Decimal(str(market.get("sov")))
                        home_line = cls._line_key(-home_point)
                    except (InvalidOperation, ValueError, TypeError):
                        home_line = None
                    if home_line:
                        mapped = {f"home_margin_over_{home_line}": names["1"]}
            elif fixture.sport == "basketball" and (market_type, subtype) == (2, 114):
                line = cls._line_key(market.get("sov"))
                if line and "Üst" in names and "Alt" in names:
                    mapped = {f"over_{line}": names["Üst"], f"under_{line}": names["Alt"]}

            for key, price in mapped.items():
                if key in result:
                    ambiguous.add(key)
                else:
                    result[key] = price
        for key in ambiguous:
            result.pop(key, None)
        return result

    def _exact_team_search_slug(
        self, payload: Mapping[str, Any], expected_name: str
    ) -> tuple[str | None, bool]:
        """Return one canonical slug only for an exact team-name search result."""
        slugs: set[str] = set()

        def visit(node: Any, in_team_group: bool = False) -> None:
            if isinstance(node, list):
                for item in node:
                    visit(item, in_team_group)
                return
            if not isinstance(node, Mapping):
                return

            name = node.get("name") or node.get("title") or node.get("display_name")
            kind = str(
                node.get("type") or node.get("entity_type") or node.get("category") or ""
            ).casefold()
            url = node.get("url") or node.get("site_url") or node.get("path") or ""
            url_path = str(url).split("?", 1)[0].split("#", 1)[0].casefold()
            url_team = any(
                part in {"team", "teams"} for part in url_path.split("/")
            )
            is_team = in_team_group or "team" in kind or url_team
            slug = node.get("slug") or node.get("team_slug") or node.get("teamSlug")
            if not isinstance(slug, str) and isinstance(url, str):
                # Search responses may expose the canonical team URL instead
                # of a dedicated slug field. Accept both /team/<slug> and
                # /teams/<slug>, but only after the result is identified as a
                # team and its display name passes the exact-name check below.
                path = url.split("?", 1)[0].split("#", 1)[0].rstrip("/")
                segments = [part for part in path.split("/") if part]
                for index, segment in enumerate(segments[:-1]):
                    if segment.casefold() in {"team", "teams"}:
                        candidate = segments[index + 1].strip()
                        if candidate and candidate.casefold() not in {"team", "teams"}:
                            slug = candidate
                            break
                if not isinstance(slug, str) and is_team and segments:
                    candidate = segments[-1].strip()
                    if candidate.casefold() not in {"team", "teams", "search"}:
                        slug = candidate
            if (
                is_team and isinstance(name, str) and isinstance(slug, str)
                and slug.strip() and self._normalize(name) == self._normalize(expected_name)
            ):
                slugs.add(slug.strip())

            for key, value in node.items():
                visit(value, in_team_group or str(key).casefold() in {"team", "teams"})

        visit(payload)
        if len(slugs) == 1:
            return next(iter(slugs)), False
        return None, len(slugs) > 1

    @classmethod
    def _is_aggregate_betting_event(
        cls, competition: Any, home: Any, away: Any
    ) -> bool:
        """Reject weekly-round accumulator listings; they are not real fixtures."""
        normalized_competition = cls._normalize(competition)
        aggregate_markers = (
            "haftalık bahisler",
            "haftalik bahisler",
            "weekly bets",
            "weekly betting",
        )
        if any(marker in normalized_competition for marker in aggregate_markers):
            return True

        round_placeholder = re.compile(r"^\s*\d{1,2}\.?\s*(?:hafta|week)\b")
        return any(
            bool(round_placeholder.search(cls._normalize(team_name)))
            for team_name in (home, away)
        )

    def discover_mbs_one_fixtures(
        self,
        sportscore_client: Any,
        existing_fixtures: list[Fixture],
        *,
        now: datetime,
        start_date: date | str,
        end_date: date | str,
        max_searches: int = 350,
        max_supplemental_fixtures: int = 200,
    ) -> tuple[list[Fixture], dict[str, Any]]:
        """Build exact iddaa-sourced MBS=1/2 fixtures when SportScore omits the event.

        iddaa.com supplies the event ID, teams, competition, kickoff and supported MBS value
        flag. SportScore is used only to resolve exact-name team slugs for
        historical-form retrieval. No fuzzy names or guessed aliases are used.
        """
        if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise DataValidationError("Supplemental fixture now must be timezone-aware.")
        reference = now.astimezone(timezone.utc)

        def as_date(value: date | str, field: str) -> date:
            if isinstance(value, datetime):
                if value.tzinfo is None or value.utcoffset() is None:
                    raise DataValidationError(f"{field} datetime timezone-aware olmalıdır.")
                return value.astimezone(timezone.utc).date()
            if isinstance(value, date):
                return value
            if isinstance(value, str):
                try:
                    return date.fromisoformat(value)
                except ValueError as exc:
                    raise DataValidationError(f"{field} geçerli ISO tarih olmalıdır.") from exc
            raise DataValidationError(f"{field} date veya ISO tarih olmalıdır.")

        start_day, end_day = as_date(start_date, "start_date"), as_date(end_date, "end_date")
        if end_day < start_day:
            raise DataValidationError("Supplemental fixture date range ters olamaz.")
        if (
            isinstance(max_searches, bool) or not isinstance(max_searches, int)
            or not 1 <= max_searches <= 350
        ):
            raise DataValidationError("max_searches 1-350 arasında olmalıdır.")
        if (
            isinstance(max_supplemental_fixtures, bool)
            or not isinstance(max_supplemental_fixtures, int)
            or not 1 <= max_supplemental_fixtures <= 200
        ):
            raise DataValidationError("max_supplemental_fixtures 1-200 arasında olmalıdır.")

        stats: dict[str, Any] = {
            "status": "SUCCEEDED", "events_seen": 0, "mbs_one_events": 0,
            "mbs_two_events": 0, "mbs_supported_events": 0,
            "aggregate_betting_events_skipped": 0, "aggregate_betting_event_samples": [],
            "existing_fixture_matches": 0, "supplemental_fixtures_created": 0,
            "search_budget_limit": max_searches,
            "supplemental_fixture_budget": max_supplemental_fixtures,
            "search_requests": 0, "search_cache_hits": 0,
            "search_budget_exhausted": 0, "search_results_resolved": 0,
            "search_results_unresolved": 0,
            "unresolved_team_samples": [],
            "missing_home_slug": 0, "missing_away_slug": 0,
            "team_aliases_applied": 0,
            "ambiguous_team_searches": 0, "duplicate_event_ids_skipped": 0,
            "search_errors": [],
            "event_feed_errors": [], "sports_failed": [],
            "created_samples": [], "skipped_samples": [],
        }
        search_method = getattr(sportscore_client, "search", None)
        if not callable(search_method):
            stats["status"] = "SKIPPED_SEARCH_UNAVAILABLE"
            return [], stats

        competitions = self.client.list_competitions()
        comp_by_id = {
            str(row.get("i")): row for row in competitions
            if isinstance(row, Mapping) and row.get("i") is not None
        }
        search_cache: dict[tuple[str, str], tuple[str | None, bool]] = {}
        supplemental: list[Fixture] = []
        seen_event_ids: set[tuple[int, str]] = set()

        for sport_id, sport in ((1, "football"), (2, "basketball")):
            try:
                sport_events = self.client.get_events(sport_id)
                if not isinstance(sport_events, list):
                    raise DataValidationError(
                        f"iddaa.com {sport} event feed list biçiminde olmalıdır."
                    )
            except Exception as exc:
                stats["sports_failed"].append(sport)
                if len(stats["event_feed_errors"]) < 4:
                    stats["event_feed_errors"].append({
                        "sport": sport,
                        "error": f"{type(exc).__name__}: {str(exc)[:180]}",
                    })
                continue
            for event in sport_events:
                if len(supplemental) >= max_supplemental_fixtures:
                    break
                if not isinstance(event, Mapping):
                    continue
                stats["events_seen"] += 1
                mbs = event.get("mbc")
                if isinstance(mbs, bool) or not isinstance(mbs, int) or mbs not in {1, 2}:
                    continue
                kickoff = self._event_kickoff(event.get("d"))
                if kickoff is None:
                    continue
                if kickoff <= reference or not start_day <= kickoff.date() <= end_day:
                    continue
                competition = comp_by_id.get(str(event.get("ci")))
                if (
                    not isinstance(competition, Mapping)
                    or str(competition.get("si")) != str(sport_id)
                ):
                    continue
                comp_name = competition.get("n")
                home, away = event.get("hn"), event.get("an")
                event_id = event.get("i")
                if (
                    not isinstance(comp_name, str) or not comp_name.strip()
                    or not isinstance(home, str) or not home.strip()
                    or not isinstance(away, str) or not away.strip()
                    or isinstance(event_id, bool)
                    or not isinstance(event_id, (int, str))
                    or not str(event_id).strip()
                ):
                    continue
                stats["mbs_supported_events"] += 1
                if mbs == 1:
                    stats["mbs_one_events"] += 1
                else:
                    stats["mbs_two_events"] += 1
                event_key = (sport_id, str(event_id).strip())
                if event_key in seen_event_ids:
                    stats["duplicate_event_ids_skipped"] += 1
                    continue
                seen_event_ids.add(event_key)

                if self._is_aggregate_betting_event(comp_name, home, away):
                    stats["aggregate_betting_events_skipped"] += 1
                    if len(stats["aggregate_betting_event_samples"]) < 10:
                        stats["aggregate_betting_event_samples"].append({
                            "event_id": str(event_id).strip(),
                            "competition": comp_name.strip(),
                            "home": home.strip(),
                            "away": away.strip(),
                            "kickoff": kickoff.isoformat(),
                        })
                    continue

                normalized_home, home_aliased = self._normalize_team(home, comp_name)
                normalized_away, away_aliased = self._normalize_team(away, comp_name)
                stats["team_aliases_applied"] += int(home_aliased) + int(away_aliased)
                already_covered = any(
                    fixture.sport == sport
                    and self._normalize(fixture.home_name) == normalized_home
                    and self._normalize(fixture.away_name) == normalized_away
                    and self._normalize_competition(fixture.competition)
                    == self._normalize_competition(comp_name)
                    and abs((
                        fixture.kickoff.astimezone(timezone.utc) - kickoff
                    ).total_seconds()) <= self.KICKOFF_TOLERANCE.total_seconds()
                    for fixture in existing_fixtures
                )
                if already_covered:
                    stats["existing_fixture_matches"] += 1
                    continue

                resolved: dict[str, str | None] = {}
                # Keep the provider's display spelling for search requests. The
                # canonical fixture name is normalized for identity comparisons,
                # but lowercasing the query can break providers (and exact-search
                # adapters) that index/display names with their original casing.
                def search_name(raw_name: str) -> str:
                    normalized = self._normalize(raw_name)
                    scoped_key = self._normalize_competition(comp_name) + "::" + normalized
                    alias = self.team_map.get(scoped_key) or self.team_map.get(normalized)
                    return alias.strip() if isinstance(alias, str) and alias.strip() else raw_name.strip()

                for side, raw_team_name in (("home", home), ("away", away)):
                    team_name = search_name(raw_team_name)
                    cache_key = (sport, self._normalize(team_name))
                    if cache_key in search_cache:
                        stats["search_cache_hits"] += 1
                        slug, ambiguous = search_cache[cache_key]
                    else:
                        if stats["search_requests"] >= max_searches:
                            stats["search_budget_exhausted"] += 1
                            slug, ambiguous = None, False
                        else:
                            stats["search_requests"] += 1
                            try:
                                payload = search_method(
                                    team_name, sport=sport, limit=30,
                                    max_retries=0, timeout=8, max_slot_wait=5.0,
                                )
                                slug, ambiguous = self._exact_team_search_slug(payload, team_name)
                                if not slug and len(stats["unresolved_team_samples"]) < 40:
                                    stats["unresolved_team_samples"].append({
                                        "sport": sport,
                                        "event_id": str(event_id).strip(),
                                        "competition": comp_name.strip(),
                                        "side": side,
                                        "source_team_name": raw_team_name.strip(),
                                        "query": team_name,
                                        "ambiguous": bool(ambiguous),
                                        "response_keys": sorted(str(key) for key in payload)[:12],
                                        "candidate_names": self._team_search_candidate_names(payload)[:8],
                                    })
                            except Exception as exc:
                                slug, ambiguous = None, False
                                if len(stats["search_errors"]) < 10:
                                    stats["search_errors"].append({
                                        "sport": sport, "team": team_name,
                                        "error": f"{type(exc).__name__}: {str(exc)[:140]}",
                                    })
                            search_cache[cache_key] = (slug, ambiguous)
                            if slug:
                                stats["search_results_resolved"] += 1
                            else:
                                stats["search_results_unresolved"] += 1
                    if ambiguous:
                        stats["ambiguous_team_searches"] += 1
                    resolved[side] = slug

                if not resolved["home"]:
                    stats["missing_home_slug"] += 1
                if not resolved["away"]:
                    stats["missing_away_slug"] += 1
                if not resolved["home"] or not resolved["away"]:
                    if len(stats["skipped_samples"]) < 40:
                        stats["skipped_samples"].append({
                            "event_id": str(event_id), "sport": sport,
                            "competition": comp_name.strip(), "mbs": mbs,
                            "kickoff": kickoff.isoformat(),
                            "home": home, "away": away,
                            "home_slug_found": bool(resolved["home"]),
                            "away_slug_found": bool(resolved["away"]),
                        })
                    continue
                if len(supplemental) >= max_supplemental_fixtures:
                    break

                fixture = Fixture(
                    sport=sport,
                    home_name=normalized_home,
                    away_name=normalized_away,
                    competition=comp_name.strip(),
                    kickoff=kickoff,
                    provider="iddaa.com",
                    provider_match_id=str(event_id).strip(),
                    source_payload={
                        "source": "iddaa.com",
                        "iddaa_event_id": str(event_id).strip(),
                        "mbc": mbs,
                        "competition": comp_name.strip(),
                        "iddaa_home_name": home.strip(),
                        "iddaa_away_name": away.strip(),
                        "home": {"name": normalized_home, "slug": resolved["home"]},
                        "away": {"name": normalized_away, "slug": resolved["away"]},
                        "home_slug": resolved["home"],
                        "away_slug": resolved["away"],
                    },
                )
                supplemental.append(fixture)
                if len(stats["created_samples"]) < 10:
                    stats["created_samples"].append({
                        "event_id": str(event_id), "sport": sport,
                        "home": normalized_home, "away": normalized_away,
                        "iddaa_home": home.strip(), "iddaa_away": away.strip(),
                        "competition": comp_name.strip(),
                        "kickoff": kickoff.isoformat(),
                    })

        stats["supplemental_fixtures_created"] = len(supplemental)
        if stats["sports_failed"]:
            stats["status"] = (
                "FAILED_NO_SPORT_FEEDS"
                if len(stats["sports_failed"]) == len(self.SPORT_IDS)
                else "PARTIAL"
            )
        return supplemental, stats

    def fetch_for_fixtures(
        self, fixtures: list[Fixture], *, now: datetime | None = None
    ) -> tuple[IddaaOddsSnapshot, dict[str, Any]]:
        reference = now or self.clock()
        if not isinstance(reference, datetime) or reference.tzinfo is None or reference.utcoffset() is None:
            raise DataValidationError("iddaa.com referans zamanı saat dilimli datetime olmalıdır.")
        reference = reference.astimezone(timezone.utc)
        if not isinstance(fixtures, list) or any(not isinstance(row, Fixture) for row in fixtures):
            raise DataValidationError("iddaa.com odds için Fixture listesi gereklidir.")
        upcoming = [f for f in fixtures if f.sport in self.SPORT_IDS and f.kickoff.astimezone(timezone.utc) > reference]
        stats: dict[str, Any] = {
            "status": "SUCCEEDED", "source": "iddaa.com:sportsbookv2",
            "fixtures_considered": len(upcoming), "events_returned": 0,
            "upcoming_events": 0, "events_mbs_not_one": 0, "events_mbs_one": 0,
            "events_mbs_two": 0, "events_mbs_supported": 0,
            "events_identity_matched": 0, "fixtures_priced": 0,
            "events_mbs_one_identity_matched": 0, "events_mbs_two_identity_matched": 0,
            "fixtures_mbs_one_priced": 0, "fixtures_mbs_two_priced": 0,
            "prices_mapped": 0, "team_name_mismatches": 0,
            "events_without_fixture_at_kickoff": 0,
            "events_without_competition_fixture_at_kickoff": 0,
            "competition_mismatches": 0, "kickoff_mismatches": 0,
            "ambiguous_events_skipped": 0, "events_without_usable_markets": 0,
            "events_missing_id": 0, "team_aliases_applied": 0,
            "unmapped_competitions": [], "team_name_mismatch_samples": [],
            "competition_mismatch_samples": [], "unmatched_mbs_one_samples": [],
            "market_timestamp_available": False, "mbs_one_only": False,
            "mbs_supported_values": [1, 2],
            "event_details_attempted": 0, "event_details_succeeded": 0,
            "event_details_failed": 0, "event_details_identity_mismatch": 0,
            "event_details_mbs_mismatch": 0, "event_details_markets_used": 0,
            # Diagnostic-only identity checks for unsupported MBS values.
            # Exact MBS=1 and MBS=2 events may enter the price map.
            "events_mbs_not_one_identity_matched": 0,
            "events_mbs_not_one_identity_matched_by_sport": {
                "football": 0, "basketball": 0,
            },
            "events_mbs_not_one_identity_samples": [],
            "events_returned_by_sport": {"football": 0, "basketball": 0},
            "events_mbs_one_by_sport": {"football": 0, "basketball": 0},
            "events_mbs_not_one_by_sport": {"football": 0, "basketball": 0},
            "mbs_value_counts_by_sport": {"football": {}, "basketball": {}},
            "fixtures_considered_by_sport": {
                sport: sum(1 for fixture in upcoming if fixture.sport == sport)
                for sport in self.SPORT_IDS
            },
            "fixtures_priced_by_sport": {"football": 0, "basketball": 0},
            "market_type_counts": {},
            "unsupported_market_type_counts": {},
            "supported_market_blocks_seen": 0,
            "mapped_market_key_counts": {},
        }
        if not upcoming:
            return IddaaOddsSnapshot(
                "iddaa.com", reference, {}, source="iddaa.com:sportsbookv2",
                parity_verified=True, mbs_one_verified=True,
            ), stats

        competitions = self.client.list_competitions()
        comp_by_id: dict[str, dict[str, Any]] = {}
        for row in competitions:
            comp_id = row.get("i")
            if comp_id is not None:
                comp_by_id[str(comp_id)] = row

        events_by_sport: dict[int, list[dict[str, Any]]] = {}
        for sport_id in sorted({self.SPORT_IDS[f.sport] for f in upcoming}):
            events_by_sport[sport_id] = self.client.get_events(sport_id)
            sport = "football" if sport_id == 1 else "basketball"
            stats["events_returned"] += len(events_by_sport[sport_id])
            stats["events_returned_by_sport"][sport] = len(events_by_sport[sport_id])

        fixture_index: dict[tuple[str, str, str], list[Fixture]] = {}
        for fixture in upcoming:
            fixture_index.setdefault((
                fixture.sport,
                self._normalize(fixture.home_name),
                self._normalize(fixture.away_name),
            ), []).append(fixture)
        catalogue_names = {
            (str(row.get("si")), self._normalize(row.get("n")))
            for row in competitions if isinstance(row, Mapping)
        }
        for fixture in upcoming:
            expected = self._normalized_league_map.get(
                self._normalize(fixture.competition), fixture.competition
            )
            sport_id = self.SPORT_IDS[fixture.sport]
            if (str(sport_id), self._normalize(expected)) not in catalogue_names:
                stats["unmapped_competitions"].append(fixture.competition)

        matched: dict[str, list[tuple[Mapping[str, Any], Fixture]]] = {}
        for sport_id, events in events_by_sport.items():
            sport = "football" if sport_id == 1 else "basketball"
            sport_fixtures = [fixture for fixture in upcoming if fixture.sport == sport]
            for event in events:
                if not isinstance(event, Mapping):
                    continue
                kickoff = self._event_kickoff(event.get("d"))
                if kickoff is None:
                    continue
                if kickoff <= reference:
                    continue
                stats["upcoming_events"] += 1
                mbs = event.get("mbc")
                mbs_is_supported = (
                    not isinstance(mbs, bool)
                    and isinstance(mbs, int)
                    and mbs in {1, 2}
                )
                mbs_is_one = mbs_is_supported and mbs == 1
                mbs_is_two = mbs_is_supported and mbs == 2
                value_counts = stats["mbs_value_counts_by_sport"][sport]
                if isinstance(mbs, bool):
                    mbs_key = "boolean_true" if mbs else "boolean_false"
                elif mbs is None:
                    mbs_key = "missing_or_null"
                elif isinstance(mbs, int):
                    mbs_key = str(mbs)
                elif isinstance(mbs, float):
                    mbs_key = f"float:{mbs:g}"
                elif isinstance(mbs, str):
                    mbs_key = f"text:{mbs[:30]}"
                else:
                    mbs_key = f"type:{type(mbs).__name__}"
                value_counts[mbs_key] = value_counts.get(mbs_key, 0) + 1
                if mbs_is_one:
                    stats["events_mbs_one"] += 1
                    stats["events_mbs_supported"] += 1
                    stats["events_mbs_one_by_sport"][sport] += 1
                elif mbs_is_two:
                    stats["events_mbs_two"] += 1
                    stats["events_mbs_supported"] += 1
                else:
                    stats["events_mbs_not_one"] += 1
                    stats["events_mbs_not_one_by_sport"][sport] += 1
                comp = comp_by_id.get(str(event.get("ci")))
                if not isinstance(comp, Mapping) or str(comp.get("si")) != str(sport_id):
                    continue
                comp_name = comp.get("n")
                home, home_aliased = self._normalize_team(event.get("hn"), comp_name)
                away, away_aliased = self._normalize_team(event.get("an"), comp_name)
                stats["team_aliases_applied"] += int(home_aliased) + int(away_aliased)
                if not home or not away or not isinstance(comp_name, str):
                    continue
                named = fixture_index.get((sport, home, away), [])
                if not named:
                    time_candidates = [
                        fixture for fixture in sport_fixtures
                        if abs((fixture.kickoff.astimezone(timezone.utc) - kickoff).total_seconds())
                        <= self.KICKOFF_TOLERANCE.total_seconds()
                    ]
                    same_competition_candidates = [
                        fixture for fixture in time_candidates
                        if self._normalize_competition(fixture.competition)
                        == self._normalize_competition(comp_name)
                    ]
                    if not time_candidates:
                        stats["events_without_fixture_at_kickoff"] += 1
                    elif not same_competition_candidates:
                        stats["events_without_competition_fixture_at_kickoff"] += 1
                    else:
                        stats["team_name_mismatches"] += 1
                    sample = {
                        "event_id": str(event.get("i")), "iddaa_home": event.get("hn"),
                        "iddaa_away": event.get("an"), "iddaa_competition": comp_name,
                        "kickoff_utc": kickoff.isoformat(),
                        "same_time_fixture_candidate_count": len(time_candidates),
                        "same_time_fixture_candidates": [{
                            "home": fixture.home_name, "away": fixture.away_name,
                            "competition": fixture.competition,
                            "home_name_exact": self._normalize(fixture.home_name) == self._normalize(home),
                            "away_name_exact": self._normalize(fixture.away_name) == self._normalize(away),
                        } for fixture in time_candidates[:10]],
                        "same_competition_candidates": [{
                            "home": fixture.home_name, "away": fixture.away_name,
                            "competition": fixture.competition,
                        } for fixture in same_competition_candidates[:10]],
                    }
                    if same_competition_candidates and len(stats["team_name_mismatch_samples"]) < 40:
                        stats["team_name_mismatch_samples"].append(sample)
                    if len(stats["unmatched_mbs_one_samples"]) < 40:
                        stats["unmatched_mbs_one_samples"].append(sample)
                    continue
                comp_matches = [
                    fixture for fixture in named
                    if self._normalize_competition(fixture.competition)
                    == self._normalize_competition(comp_name)
                ]
                if not comp_matches:
                    stats["competition_mismatches"] += 1
                    time_candidates = [
                        fixture for fixture in named
                        if abs((fixture.kickoff.astimezone(timezone.utc) - kickoff).total_seconds())
                        <= self.KICKOFF_TOLERANCE.total_seconds()
                    ]
                    sample = {
                        "event_id": str(event.get("i")), "iddaa_home": event.get("hn"),
                        "iddaa_away": event.get("an"), "iddaa_competition": comp_name,
                        "sportscore_fixtures": [{
                            "home": fixture.home_name, "away": fixture.away_name,
                            "competition": fixture.competition,
                        } for fixture in time_candidates[:3]],
                        "kickoff_utc": kickoff.isoformat(),
                    }
                    if len(stats["competition_mismatch_samples"]) < 12:
                        stats["competition_mismatch_samples"].append(sample)
                    continue
                candidates = [
                    fixture for fixture in comp_matches
                    if abs((fixture.kickoff.astimezone(timezone.utc) - kickoff).total_seconds())
                    <= self.KICKOFF_TOLERANCE.total_seconds()
                ]
                if not candidates:
                    stats["kickoff_mismatches"] += 1
                    continue
                if len(candidates) != 1:
                    stats["ambiguous_events_skipped"] += 1
                    continue
                event_id = event.get("i")
                if isinstance(event_id, bool) or not isinstance(event_id, (int, str)) or not str(event_id).strip():
                    stats["events_missing_id"] += 1
                    continue
                fixture = candidates[0]
                if not mbs_is_supported:
                    # Unknown, missing, malformed and unsupported MBS values fail closed.
                    # They are counted for diagnostics but never priced.
                    stats["events_mbs_not_one_identity_matched"] += 1
                    stats["events_mbs_not_one_identity_matched_by_sport"][sport] += 1
                    if len(stats["events_mbs_not_one_identity_samples"]) < 20:
                        stats["events_mbs_not_one_identity_samples"].append({
                            "event_id": str(event_id).strip(),
                            "sport": sport,
                            "mbc": mbs,
                            "home": fixture.home_name,
                            "away": fixture.away_name,
                            "competition": fixture.competition,
                            "kickoff": kickoff.isoformat(),
                        })
                    continue
                stats["events_identity_matched"] += 1
                if mbs_is_one:
                    stats["events_mbs_one_identity_matched"] += 1
                elif mbs_is_two:
                    stats["events_mbs_two_identity_matched"] += 1
                matched.setdefault(fixture.identity, []).append((event, fixture))

        mapped: dict[tuple[str, str, str], dict[str, float]] = {}
        mapped_mbs: dict[tuple[str, str, str], int] = {}
        mapped_iddaa_event_ids: dict[tuple[str, str, str], str] = {}
        for identity, rows in matched.items():
            if len(rows) != 1:
                stats["ambiguous_events_skipped"] += 1
                continue
            event, fixture = rows[0]
            event_for_prices: Mapping[str, Any] = event
            event_id = event.get("i")
            # Persist the cross-provider event ID only after the exact team,
            # competition and kickoff join above has succeeded for a supported MBS event.
            if isinstance(event_id, (str, int)) and not isinstance(event_id, bool):
                if isinstance(fixture.source_payload, dict):
                    fixture.source_payload["iddaa_com"] = {
                        "event_id": str(event_id).strip(),
                        "mbs": int(event.get("mbc")),
                        "competition": str(comp_by_id.get(str(event.get("ci")), {}).get("n", "")),
                        "home": str(event.get("hn", "")),
                        "away": str(event.get("an", "")),
                        "kickoff": self._event_kickoff(event.get("d")).isoformat(),
                    }
            detail_method = getattr(self.client, "get_event_details", None)
            if callable(detail_method):
                stats["event_details_attempted"] += 1
                try:
                    detail = detail_method(event_id)
                except Exception:
                    # The list event was already identity-checked and MBS=1.
                    # Detail failure is observable and falls back to that same
                    # event's embedded markets; it never changes its identity.
                    stats["event_details_failed"] += 1
                else:
                    detail_id = detail.get("i", detail.get("id")) if isinstance(detail, Mapping) else None
                    if detail_id is not None and str(detail_id).strip() != str(event_id).strip():
                        stats["event_details_identity_mismatch"] += 1
                        continue
                    detail_mbs = detail.get("mbc") if isinstance(detail, Mapping) else None
                    if detail_mbs is not None and (
                        isinstance(detail_mbs, bool) or not isinstance(detail_mbs, int)
                        or detail_mbs != event.get("mbc")
                    ):
                        stats["event_details_mbs_mismatch"] += 1
                        continue
                    detail_markets = detail.get("m") if isinstance(detail, Mapping) else None
                    if (
                        isinstance(detail_markets, list)
                        and detail_markets
                        and all(isinstance(item, Mapping) for item in detail_markets)
                    ):
                        event_for_prices = dict(event)
                        event_for_prices["m"] = detail_markets
                        stats["event_details_succeeded"] += 1
                        stats["event_details_markets_used"] += len(detail_markets)
            snapshot_key = (
                fixture.sport.casefold(),
                fixture.provider.casefold(),
                fixture.provider_match_id,
            )
            # This ID is linkable only after exact teams, competition, kickoff,
            # MBS and optional event-detail identity validation have all passed.
            mapped_iddaa_event_ids[snapshot_key] = str(event_id).strip()
            raw_market_blocks = event_for_prices.get("m")
            if isinstance(raw_market_blocks, list):
                supported_types = self.SUPPORTED_MARKET_TYPES.get(fixture.sport, frozenset())
                for raw_market in raw_market_blocks:
                    if not isinstance(raw_market, Mapping):
                        continue
                    raw_type, raw_subtype = raw_market.get("t"), raw_market.get("st")
                    market_label = f"{fixture.sport}:{raw_type}:{raw_subtype}"
                    stats["market_type_counts"][market_label] = (
                        stats["market_type_counts"].get(market_label, 0) + 1
                    )
                    if (
                        not isinstance(raw_type, bool)
                        and isinstance(raw_type, int)
                        and not isinstance(raw_subtype, bool)
                        and isinstance(raw_subtype, int)
                        and (raw_type, raw_subtype) in supported_types
                    ):
                        stats["supported_market_blocks_seen"] += 1
                    else:
                        stats["unsupported_market_type_counts"][market_label] = (
                            stats["unsupported_market_type_counts"].get(market_label, 0) + 1
                        )
            prices = self._market_prices(fixture, event_for_prices)
            for market_key in prices:
                label = f"{fixture.sport}:{market_key}"
                stats["mapped_market_key_counts"][label] = (
                    stats["mapped_market_key_counts"].get(label, 0) + 1
                )
            if not prices:
                stats["events_without_usable_markets"] += 1
                continue
            key = (fixture.sport.casefold(), fixture.provider.casefold(), fixture.provider_match_id)
            if key in mapped:
                stats["ambiguous_events_skipped"] += 1
                mapped.pop(key, None)
                mapped_mbs.pop(key, None)
                mapped_iddaa_event_ids.pop(key, None)
                continue
            mapped[key] = prices
            mapped_mbs[key] = int(event.get("mbc"))
            stats["fixtures_priced"] += 1
            if event.get("mbc") == 1:
                stats["fixtures_mbs_one_priced"] += 1
            elif event.get("mbc") == 2:
                stats["fixtures_mbs_two_priced"] += 1
            stats["fixtures_priced_by_sport"][fixture.sport] += 1
            stats["prices_mapped"] += len(prices)

        stats["unmapped_competitions"] = sorted(set(stats["unmapped_competitions"]))
        eligible_events = int(stats["events_mbs_one"])
        stats["mbs_one_identity_match_rate"] = (
            stats["events_mbs_one_identity_matched"] / eligible_events if eligible_events else 0.0
        )
        stats["mbs_one_priced_rate"] = (
            stats["fixtures_mbs_one_priced"] / eligible_events if eligible_events else 0.0
        )
        mbs_two_events = int(stats["events_mbs_two"])
        stats["mbs_two_identity_match_rate"] = (
            stats["events_mbs_two_identity_matched"] / mbs_two_events if mbs_two_events else 0.0
        )
        stats["mbs_two_priced_rate"] = (
            stats["fixtures_mbs_two_priced"] / mbs_two_events if mbs_two_events else 0.0
        )
        captured_at = self.clock()
        if not isinstance(captured_at, datetime) or captured_at.tzinfo is None or captured_at.utcoffset() is None:
            raise DataValidationError("iddaa.com capture time timezone-aware olmalıdır.")
        captured_at = captured_at.astimezone(timezone.utc)
        evidence_method = getattr(self.client, "source_timestamp_evidence", None)
        timestamp_evidence = evidence_method() if callable(evidence_method) else {}
        timestamp_evidence = (
            timestamp_evidence if isinstance(timestamp_evidence, Mapping) else {}
        )
        source_timestamp_verified = timestamp_evidence.get("verified") is True
        response_capture_verified = timestamp_evidence.get("response_capture_verified") is True
        raw_http_date = timestamp_evidence.get("http_date_oldest_observed")
        http_date_at = None
        capture_lag_seconds: float | None = None
        capture_failure_reasons: list[str] = []
        if isinstance(raw_http_date, str):
            try:
                parsed_http_date = datetime.fromisoformat(raw_http_date.replace("Z", "+00:00"))
                if parsed_http_date.tzinfo is not None and parsed_http_date.utcoffset() is not None:
                    http_date_at = parsed_http_date.astimezone(timezone.utc)
                    capture_lag_seconds = (captured_at - http_date_at).total_seconds()
                else:
                    capture_failure_reasons.append("HTTP_DATE_TIMEZONE_MISSING")
            except ValueError:
                capture_failure_reasons.append("HTTP_DATE_UNPARSEABLE")
        else:
            capture_failure_reasons.append("HTTP_DATE_MISSING")

        observation_count = int(timestamp_evidence.get("observation_count", 0) or 0)
        if observation_count < 1:
            capture_failure_reasons.append("NO_HTTP_OBSERVATIONS")
        if capture_lag_seconds is not None:
            if capture_lag_seconds < 0:
                capture_failure_reasons.append("HTTP_DATE_IN_FUTURE")
            elif capture_lag_seconds > 900:
                capture_failure_reasons.append("OLDEST_HTTP_DATE_OLDER_THAN_15_MINUTES")
        if int(timestamp_evidence.get("http_age_seconds_max", 10**9) or 0) > 900:
            capture_failure_reasons.append("HTTP_AGE_OVER_15_MINUTES")
        if int(timestamp_evidence.get("http_age_invalid_count", 0) or 0) > 0:
            capture_failure_reasons.append("HTTP_AGE_UNPARSEABLE")
        if int(timestamp_evidence.get("http_date_observation_count", 0) or 0) != observation_count:
            capture_failure_reasons.append("HTTP_DATE_OBSERVATION_COUNT_MISMATCH")
        if int(timestamp_evidence.get("http_cache_control_observation_count", 0) or 0) != observation_count:
            capture_failure_reasons.append("CACHE_CONTROL_OBSERVATION_COUNT_MISMATCH")
        cache_controls = [str(value).casefold() for value in timestamp_evidence.get("http_cache_control_values", [])]
        if not cache_controls or not all("no-store" in value and "no-cache" in value for value in cache_controls):
            capture_failure_reasons.append("CACHE_CONTROL_NOT_NO_STORE_NO_CACHE")
        response_capture_verified = response_capture_verified and not capture_failure_reasons
        if not response_capture_verified and not capture_failure_reasons:
            capture_failure_reasons.append("HTTP_CAPTURE_EVIDENCE_GATE_FAILED")
        source_updated_at = None
        raw_source_updated_at = timestamp_evidence.get("source_updated_at")
        if source_timestamp_verified and isinstance(raw_source_updated_at, str):
            try:
                parsed_source_updated_at = datetime.fromisoformat(
                    raw_source_updated_at.replace("Z", "+00:00")
                )
                if parsed_source_updated_at.tzinfo is not None and parsed_source_updated_at.utcoffset() is not None:
                    source_updated_at = parsed_source_updated_at.astimezone(timezone.utc)
                else:
                    source_timestamp_verified = False
            except ValueError:
                source_timestamp_verified = False
        else:
            source_timestamp_verified = False
        stats.update({
            "market_timestamp_available": source_timestamp_verified,
            "source_timestamp_verified": source_timestamp_verified,
            "response_capture_verified": response_capture_verified,
            "source_timestamp_source": (
                timestamp_evidence.get("source") if source_timestamp_verified else None
            ),
            "source_timestamp_observation_count": int(
                timestamp_evidence.get("observation_count", 0) or 0
            ),
            "source_timestamp_missing_count": int(
                timestamp_evidence.get("missing_count", 0) or 0
            ),
            "http_date_observation_count": int(
                timestamp_evidence.get("http_date_observation_count", 0) or 0
            ),
            "http_date_oldest_observed": timestamp_evidence.get("http_date_oldest_observed"),
            "http_date_newest_observed": timestamp_evidence.get("http_date_newest_observed"),
            "http_capture_lag_seconds": capture_lag_seconds,
            "http_age_observation_count": int(
                timestamp_evidence.get("http_age_observation_count", 0) or 0
            ),
            "http_age_header_present_count": int(
                timestamp_evidence.get("http_age_header_present_count", 0) or 0
            ),
            "http_age_invalid_count": int(
                timestamp_evidence.get("http_age_invalid_count", 0) or 0
            ),
            "http_age_seconds_max": timestamp_evidence.get("http_age_seconds_max"),
            "response_capture_failure_reasons": capture_failure_reasons,
            "http_cache_control_observation_count": int(
                timestamp_evidence.get("http_cache_control_observation_count", 0) or 0
            ),
            "http_cache_control_values": list(
                timestamp_evidence.get("http_cache_control_values", [])
            )[:10],
            "http_etag_observation_count": int(
                timestamp_evidence.get("http_etag_observation_count", 0) or 0
            ),
            "http_expires_observation_count": int(
                timestamp_evidence.get("http_expires_observation_count", 0) or 0
            ),
            "payload_schema_observations": dict(
                timestamp_evidence.get("payload_schema_observations", {})
            ),
            "payload_field_counts": dict(
                timestamp_evidence.get("payload_field_counts", {})
            ),
            "timestamp_candidate_field_types": dict(
                timestamp_evidence.get("timestamp_candidate_field_types", {})
            ),
            "source_updated_at": source_updated_at.isoformat() if source_updated_at else None,
            "source_updated_at_oldest_observed": timestamp_evidence.get("oldest_observed_at"),
            "source_updated_at_newest_observed": timestamp_evidence.get("newest_observed_at"),
        })
        snapshot = IddaaOddsSnapshot(
            bookmaker="iddaa.com", captured_at=captured_at, fixtures=mapped,
            source="iddaa.com:sportsbookv2", parity_verified=True,
            mbs_one_verified=bool(mapped_mbs) and all(value == 1 for value in mapped_mbs.values()),
            fixture_mbs=mapped_mbs,
            fixture_iddaa_event_ids=mapped_iddaa_event_ids,
            source_updated_at=source_updated_at,
            source_timestamp_verified=source_timestamp_verified,
            source_timestamp_source=(
                timestamp_evidence.get("source") if source_timestamp_verified else None
            ),
            response_capture_verified=response_capture_verified,
        )
        return snapshot, stats
