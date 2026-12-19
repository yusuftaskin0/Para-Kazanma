
import re
import threading
import time
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import Any, Dict, List, Optional
from urllib.parse import urlsplit

import requests


class SportScoreError(Exception):
    """SportScore API hataları."""


class SportScoreClient:
    WIDGET_BASE_URL = "https://sportscore.com/api/widget"
    FIXTURES_BASE_URL = "https://sportscore.com/api/v1"

    SUPPORTED_SPORTS = ("football", "basketball")
    SUPPORTED_STATUSES = ("live", "finished", "upcoming")

    DEFAULT_TIMEOUT = 20
    MAX_RETRIES = 4
    BACKOFF_FACTOR = 1.5
    MAX_BACKOFF = 30
    DEFAULT_MIN_REQUEST_INTERVAL = 1.0

    def __init__(
        self,
        timeout: int = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
        backoff_factor: float = BACKOFF_FACTOR,
        min_request_interval: float = DEFAULT_MIN_REQUEST_INTERVAL,
    ):
        if not isinstance(timeout, int) or isinstance(timeout, bool):
            raise ValueError("timeout tam sayı olmalı.")

        if timeout <= 0:
            raise ValueError("timeout pozitif olmalı.")

        if not isinstance(max_retries, int) or isinstance(max_retries, bool):
            raise ValueError("max_retries tam sayı olmalı.")

        if not 0 <= max_retries <= 10:
            raise ValueError("max_retries 0 ile 10 arasında olmalı.")

        if backoff_factor < 0:
            raise ValueError("backoff_factor negatif olamaz.")
        if isinstance(min_request_interval, bool) or not isinstance(min_request_interval, (int, float)) or min_request_interval < 0:
            raise ValueError("min_request_interval negatif olmayan sayı olmalıdır.")

        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.min_request_interval = float(min_request_interval)
        self._request_lock = threading.Lock()
        self._next_request_at = 0.0

        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "QuantitativeRiskEngine/7.1"
        })

        self.closed = False

    # ---------------------------------------------------------
    # VALIDATION
    # ---------------------------------------------------------

    def _ensure_open(self):
        if self.closed:
            raise SportScoreError(
                "SportScoreClient kapatılmış. Yeni bir istemci oluşturun."
            )

    def _validate_sport(self, sport: str) -> str:
        if not isinstance(sport, str):
            raise ValueError("sport metin olmalı.")

        sport = sport.strip().lower()

        if sport not in self.SUPPORTED_SPORTS:
            raise ValueError(
                f"Desteklenmeyen spor: {sport}"
            )

        return sport

    @staticmethod
    def _validate_limit(limit: int, maximum: int = 100):
        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("limit tam sayı olmalı.")

        if not 1 <= limit <= maximum:
            raise ValueError(
                f"limit 1 ile {maximum} arasında olmalı."
            )

    @staticmethod
    def _validate_date(value: Any) -> str:
        if isinstance(value, datetime):
            return value.date().isoformat()

        if isinstance(value, date):
            return value.isoformat()

        if not isinstance(value, str):
            raise ValueError("Tarih YYYY-MM-DD formatında olmalı.")

        try:
            return date.fromisoformat(value.strip()).isoformat()
        except ValueError as exc:
            raise ValueError(
                f"Geçersiz tarih: {value}. YYYY-MM-DD kullanın."
            ) from exc

    @staticmethod
    def _validate_text(value: Optional[str], field: str):
        if value is None:
            return None

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} geçerli bir metin olmalı.")

        return value.strip()

    # ---------------------------------------------------------
    # RETRY AND HTTP
    # ---------------------------------------------------------

    @staticmethod
    def _retry_after(response) -> Optional[float]:
        if response is None:
            return None

        value = response.headers.get("Retry-After")

        if not value:
            return None

        try:
            return max(0, float(value))
        except ValueError:
            pass

        try:
            retry_date = parsedate_to_datetime(value)
            return max(
                0,
                (retry_date - datetime.now(retry_date.tzinfo)).total_seconds()
            )
        except (TypeError, ValueError, OverflowError):
            return None

    def _wait_for_request_slot(self) -> None:
        """Serialize request starts to avoid bursts across endpoint calls."""
        with self._request_lock:
            now = time.monotonic()
            delay = max(0.0, self._next_request_at - now)
            if delay:
                time.sleep(delay)
            self._next_request_at = time.monotonic() + self.min_request_interval

    def _get(
        self,
        url: str,
        params: Dict[str, Any],
        *,
        max_retries: Optional[int] = None,
        timeout: Optional[int] = None,
    ) -> Any:
        self._ensure_open()

        retry_count = self.max_retries if max_retries is None else max_retries
        request_timeout = self.timeout if timeout is None else timeout
        if isinstance(request_timeout, bool) or not isinstance(request_timeout, int) or request_timeout <= 0:
            raise ValueError("timeout pozitif tam sayı olmalıdır.")
        if isinstance(retry_count, bool) or not isinstance(retry_count, int) or not 0 <= retry_count <= 10:
            raise ValueError("max_retries 0 ile 10 arasında olmalıdır.")

        last_error = None

        for attempt in range(retry_count + 1):
            response = None

            try:
                self._wait_for_request_slot()
                response = self.session.get(
                    url,
                    params=params,
                    timeout=request_timeout
                )

                if response.status_code == 429 or response.status_code >= 500:
                    if attempt < retry_count:
                        retry_after = self._retry_after(response)

                        delay = (
                            retry_after
                            if retry_after is not None
                            else min(
                                self.MAX_BACKOFF,
                                self.backoff_factor * (2 ** attempt)
                            )
                        )

                        response.close()
                        time.sleep(min(delay, self.MAX_BACKOFF))
                        continue

                response.raise_for_status()

                try:
                    return response.json()

                except ValueError as exc:
                    raise SportScoreError(
                        f"Geçersiz JSON yanıtı: {url}"
                    ) from exc

            except requests.Timeout as exc:
                last_error = SportScoreError(
                    f"API zaman aşımı: {type(exc).__name__}"
                )

            except requests.HTTPError as exc:
                status = (
                    response.status_code
                    if response is not None
                    else "bilinmiyor"
                )

                raise SportScoreError(
                    f"HTTP hatası {status}: {url}"
                ) from exc

            except requests.RequestException as exc:
                last_error = SportScoreError(
                    f"Bağlantı hatası: {type(exc).__name__}"
                )

            finally:
                if response is not None:
                    response.close()

            if attempt < retry_count:
                delay = min(
                    self.MAX_BACKOFF,
                    self.backoff_factor * (2 ** attempt)
                )
                time.sleep(delay)

        raise SportScoreError(
            f"API isteği başarısız oldu. "
            f"Deneme sayısı: {retry_count + 1}. "
            f"Son hata: {last_error}"
        )

    # ---------------------------------------------------------
    # RESPONSE VALIDATION
    # ---------------------------------------------------------

    @staticmethod
    def _extract_list(data: Any, possible_keys: tuple) -> List[Dict[str, Any]]:
        if isinstance(data, list):
            items = data

        elif isinstance(data, dict):
            items = None

            for key in possible_keys:
                if isinstance(data.get(key), list):
                    items = data[key]
                    break

            if items is None and isinstance(data.get("data"), dict):
                nested = data["data"]

                for key in possible_keys:
                    if isinstance(nested.get(key), list):
                        items = nested[key]
                        break

            if items is None:
                raise SportScoreError(
                    "API yanıtında beklenen liste bulunamadı."
                )

        else:
            raise SportScoreError(
                "API beklenmeyen veri türü döndürdü."
            )

        valid_items = [
            item for item in items
            if isinstance(item, dict)
        ]

        if items and not valid_items:
            raise SportScoreError(
                "API listesinde geçerli kayıt bulunamadı."
            )

        return valid_items

    # ---------------------------------------------------------
    # WIDGET API
    # ---------------------------------------------------------

    def get_matches(
        self,
        sport: str = "football",
        limit: int = 50
    ) -> List[Dict[str, Any]]:

        sport = self._validate_sport(sport)
        self._validate_limit(limit, 50)

        data = self._get(
            f"{self.WIDGET_BASE_URL}/matches/",
            {
                "sport": sport,
                "limit": limit
            }
        )

        return self._extract_list(
            data,
            ("matches",)
        )

    def get_team_matches(
        self,
        sport: str,
        slug: str,
        limit: int = 20
    ) -> Any:

        sport = self._validate_sport(sport)
        slug = self._validate_text(slug, "slug")
        self._validate_limit(limit, 30)

        return self._get(
            f"{self.WIDGET_BASE_URL}/team/",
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
        slug: Optional[str] = None,
        *,
        max_retries: Optional[int] = None,
        timeout: Optional[int] = None,
    ) -> Any:

        sport = self._validate_sport(sport)

        match_id = self._validate_text(match_id, "match_id")
        slug = self._validate_text(slug, "slug")

        if bool(match_id) == bool(slug):
            raise ValueError(
                "Yalnızca match_id veya slug verilmelidir."
            )

        params = {"sport": sport}

        if match_id:
            params["id"] = match_id
        else:
            params["slug"] = slug

        return self._get(
            f"{self.WIDGET_BASE_URL}/match/",
            params,
            max_retries=max_retries,
            timeout=timeout,
        )

    def get_basketball_leaders(
        self,
        competition_slug: str = "nba",
        limit: int = 30
    ) -> Any:

        competition_slug = self._validate_text(
            competition_slug,
            "competition_slug"
        )

        self._validate_limit(limit, 30)

        return self._get(
            f"{self.WIDGET_BASE_URL}/leaders/",
            {
                "sport": "basketball",
                "slug": competition_slug,
                "limit": limit
            }
        )

    # ---------------------------------------------------------
    # FIXTURE API
    # ---------------------------------------------------------

    def get_fixtures(
        self,
        sport: str,
        match_date: Any,
        status: str = "upcoming",
        competition: Optional[str] = None,
        team: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Belirli bir tarihin fikstürlerini getirir.

        Tarih formatı: YYYY-MM-DD
        Status: live, finished, upcoming

        Fixture endpoint'i widget endpoint'inden ayrıdır.
        """

        sport = self._validate_sport(sport)
        match_date = self._validate_date(match_date)

        if not isinstance(status, str):
            raise ValueError("status metin olmalı.")

        status = status.strip().lower()

        if status not in self.SUPPORTED_STATUSES:
            raise ValueError(
                "status live, finished veya upcoming olmalı."
            )

        self._validate_limit(limit, 100)

        competition = self._validate_text(
            competition,
            "competition"
        )

        team = self._validate_text(
            team,
            "team"
        )

        params = {
            "sport": sport,
            "date": match_date,
            "status": status,
            "limit": limit
        }

        if competition:
            params["competition"] = competition

        if team:
            params["team"] = team

        data = self._get(
            f"{self.FIXTURES_BASE_URL}/fixtures/",
            params
        )

        return self._extract_list(
            data,
            ("fixtures", "matches", "results")
        )

    def get_fixtures_range(
        self,
        sport: str,
        start_date: Any,
        end_date: Any,
        status: str = "upcoming",
        competition: Optional[str] = None,
        team: Optional[str] = None,
        limit_per_day: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Tarih aralığındaki fikstürleri gün gün toplar.

        Her tarih için ayrı API isteği yapar.
        Sayfalama desteklendiğini varsaymaz.
        """

        sport = self._validate_sport(sport)

        start = date.fromisoformat(
            self._validate_date(start_date)
        )

        end = date.fromisoformat(
            self._validate_date(end_date)
        )

        if end < start:
            raise ValueError(
                "end_date start_date tarihinden önce olamaz."
            )

        if (end - start).days > 90:
            raise ValueError(
                "Tek sorguda en fazla 90 günlük aralık kullanılabilir."
            )

        self._validate_limit(limit_per_day, 100)

        all_matches = []
        seen_ids = set()

        current = start

        while current <= end:
            daily_matches = self.get_fixtures(
                sport=sport,
                match_date=current,
                status=status,
                competition=competition,
                team=team,
                limit=limit_per_day
            )

            for match in daily_matches:
                match_id = self._get_match_identity(match)

                if match_id is not None:
                    if match_id in seen_ids:
                        continue

                    seen_ids.add(match_id)

                all_matches.append(match)

            current += timedelta(days=1)

        return all_matches

    @staticmethod
    def _get_match_identity(match: Dict[str, Any]) -> Optional[str]:
        """
        API'nin sağladığı kimlik alanlarından kayıt anahtarı üretir.
        """

        for key in ("id", "match_id", "matchId", "fixture_id", "fixtureId", "pk"):
            value = match.get(key)

            if value is not None and str(value).strip():
                return str(value).strip()

        return None

    @staticmethod
    def _identity_text(value: Any) -> Optional[str]:
        if isinstance(value, str):
            return value.strip().casefold() or None
        if isinstance(value, dict):
            for key in ("name", "title", "short_name", "shortName"):
                candidate = value.get(key)
                if isinstance(candidate, str) and candidate.strip():
                    return candidate.strip().casefold()
        return None

    @staticmethod
    def _identity_time(value: Any) -> Optional[datetime]:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            stamp = float(value)
            if stamp > 10_000_000_000:
                stamp /= 1000.0
            try:
                return datetime.fromtimestamp(stamp, tz=timezone.utc)
            except (OverflowError, OSError, ValueError):
                return None

        if not isinstance(value, str) or not value.strip():
            return None

        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError:
            return None

        if parsed.tzinfo is None or parsed.utcoffset() is None:
            return None

        return parsed.astimezone(timezone.utc)

    @classmethod
    def _same_fixture_event(
        cls,
        summary: Dict[str, Any],
        detail: Dict[str, Any],
    ) -> bool:
        """Require exact teams, competition and timezone-aware kickoff equality."""
        for field in ("home", "away", "competition"):
            expected = cls._identity_text(summary.get(field))
            actual = cls._identity_text(detail.get(field))
            if expected is None or actual is None or expected != actual:
                return False

        expected_time = cls._identity_time(summary.get("time"))
        actual_time = cls._identity_time(detail.get("time"))
        return expected_time is not None and expected_time == actual_time

    @staticmethod
    def _url_match_candidate(raw_url: Any) -> str:
        if not isinstance(raw_url, str) or not raw_url.strip():
            raise SportScoreError("SportScore fikstüründe maç URL alanı yok.")

        url = raw_url.strip()
        if url.startswith("/"):
            url = "https://sportscore.com" + url

        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.hostname not in {
            "sportscore.com", "www.sportscore.com"
        }:
            raise SportScoreError("SportScore maç URL alanının alan adı güvenilir değil.")

        segments = [part for part in parsed.path.split("/") if part]
        if len(segments) < 3:
            raise SportScoreError("SportScore maç URL biçimi beklenen yapıda değil.")

        candidate = segments[-1]
        if not re.fullmatch(r"[A-Za-z0-9_-]{6,100}", candidate):
            raise SportScoreError("SportScore maç URL kimlik/slug bölümü geçersiz.")

        return candidate

    def resolve_fixture_identities(
        self,
        sport: str,
        rows: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Resolve SportScore summaries to provider-issued IDs.

        Basketball slugs are not unique across season meetings. Therefore each
        returned detail must match the exact teams, competition and kickoff.
        A bad/ambiguous row is rejected individually; it must not discard other
        valid fixtures. Detail lookups are cached per URL candidate and use a
        short retry budget to avoid long serial retry storms.
        """
        sport = self._validate_sport(sport)
        if not isinstance(rows, list):
            raise SportScoreError("SportScore fikstür kayıtları liste olmalıdır.")

        resolved: List[Dict[str, Any]] = []
        seen_ids = set()
        detail_cache: Dict[str, Any] = {}
        rejected = 0
        first_rejection: Optional[str] = None

        for row in rows:
            if not isinstance(row, dict):
                rejected += 1
                first_rejection = first_rejection or "Kayıt nesne biçiminde değil."
                continue

            existing_id = self._get_match_identity(row)
            if existing_id is not None:
                if existing_id not in seen_ids:
                    seen_ids.add(existing_id)
                    resolved.append(dict(row))
                continue

            try:
                candidate = self._url_match_candidate(row.get("url"))
                if candidate not in detail_cache:
                    try:
                        if sport == "football":
                            detail_cache[candidate] = self.get_match_details(
                                sport, match_id=candidate, max_retries=0, timeout=8
                            )
                        else:
                            detail_cache[candidate] = self.get_match_details(
                                sport, slug=candidate, max_retries=0, timeout=8
                            )
                    except SportScoreError as exc:
                        # Cache failures too: repeated fixtures with the same slug
                        # must not trigger another retry storm against the provider.
                        detail_cache[candidate] = exc

                cached_detail = detail_cache[candidate]
                if isinstance(cached_detail, SportScoreError):
                    raise SportScoreError(str(cached_detail))
                payload = cached_detail
                detail = payload.get("match") if isinstance(payload, dict) else None
                if not isinstance(detail, dict):
                    raise SportScoreError("Maç ayrıntısı geçerli match nesnesi döndürmedi.")

                provider_id = self._get_match_identity(detail)
                if provider_id is None:
                    raise SportScoreError("Maç ayrıntısında sağlayıcı kimliği yok.")

                if not self._same_fixture_event(row, detail):
                    raise SportScoreError(
                        "Slug çözümlemesi takım, lig veya başlama zamanı eşleşmedi."
                    )

                merged = dict(row)
                merged.update(detail)
                if self._get_match_identity(merged) != provider_id:
                    raise SportScoreError("Gerçek sağlayıcı kimliği birleştirme sonrası doğrulanamadı.")

                if provider_id not in seen_ids:
                    seen_ids.add(provider_id)
                    resolved.append(merged)

            except (SportScoreError, ValueError, TypeError) as exc:
                rejected += 1
                first_rejection = first_rejection or str(exc)[:180]
                continue

        if not resolved and rows:
            raise SportScoreError(
                f"{sport} fikstürlerinde doğrulanmış maç kimliği elde edilemedi; "
                f"{rejected}/{len(rows)} kayıt reddedildi. İlk neden: "
                f"{first_rejection or 'bilinmeyen doğrulama hatası'}"
            )

        if rejected:
            print(
                f"SportScore {sport}: {len(resolved)} doğrulanmış fikstür kabul edildi; "
                f"{rejected} kayıt kimlik/eşleşme kontrolünde reddedildi."
            )

        return resolved

    # ---------------------------------------------------------
    # SESSION MANAGEMENT
    # ---------------------------------------------------------

    def close(self):
        if not self.closed:
            self.session.close()
            self.closed = True

    def __enter__(self):
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
        return False
