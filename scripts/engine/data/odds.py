"""Validated iddaa.com odds snapshot import; fixture joins are provider-ID exact only."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path
import re
from typing import Mapping

from ..errors import DataValidationError


@dataclass(frozen=True, slots=True)
class IddaaOddsSnapshot:
    bookmaker: str
    captured_at: datetime
    fixtures: Mapping[tuple[str, str, str], Mapping[str, float]]
    source: str = "manual_iddaa_com"
    parity_verified: bool = True
    mbs_one_verified: bool = False
    fixture_mbs: Mapping[tuple[str, str, str], int] | None = None
    fixture_iddaa_event_ids: Mapping[tuple[str, str, str], str] | None = None
    source_updated_at: datetime | None = None
    source_timestamp_verified: bool = False
    source_timestamp_source: str | None = None
    response_capture_verified: bool = False

    MAX_AGE = timedelta(minutes=15)

    def freshness_timestamp(self) -> datetime | None:
        """Return the timestamp that actually governs quote validity.

        Direct sportsbook prices require an independently observed source
        Last-Modified timestamp. A local request/capture time is not proof that
        the bookmaker last updated the market at that time.
        """
        if self.source == "iddaa.com:sportsbookv2":
            # Prefer a verified bookmaker update clock. Otherwise accept local
            # capture time only with fresh, revalidated HTTP response evidence.
            if self.source_timestamp_verified is True:
                return self.source_updated_at
            if self.response_capture_verified is True:
                return self.captured_at
            return None
        return self.captured_at

    def is_fresh(self, *, now: datetime | None = None) -> bool:
        """True only while a verified source update or HTTP capture is within 15 minutes."""
        reference = now or datetime.now(timezone.utc)
        freshness_at = self.freshness_timestamp()
        if (
            not isinstance(reference, datetime)
            or reference.tzinfo is None
            or reference.utcoffset() is None
            or not isinstance(freshness_at, datetime)
            or freshness_at.tzinfo is None
            or freshness_at.utcoffset() is None
        ):
            return False
        age = reference.astimezone(timezone.utc) - freshness_at.astimezone(timezone.utc)
        return timedelta(0) <= age <= self.MAX_AGE

    def mbs_for(self, fixture: object) -> int | None:
        """Return the verified iddaa.com MBS for this exact fixture identity."""
        sport = getattr(fixture, "sport", None)
        provider = getattr(fixture, "provider", None)
        match_id = getattr(fixture, "provider_match_id", None)
        if not all(isinstance(value, str) and value.strip() for value in (sport, provider, match_id)):
            return None
        key = (sport.strip().casefold(), provider.strip().casefold(), match_id.strip())
        value = (self.fixture_mbs or {}).get(key)
        return value if isinstance(value, int) and not isinstance(value, bool) and value in {1, 2} else None

    def iddaa_event_id_for(self, fixture: object) -> str | None:
        """Return the official event ID only for this exact provider fixture identity."""
        sport = getattr(fixture, "sport", None)
        provider = getattr(fixture, "provider", None)
        match_id = getattr(fixture, "provider_match_id", None)
        if not all(isinstance(value, str) and value.strip() for value in (sport, provider, match_id)):
            return None
        key = (sport.strip().casefold(), provider.strip().casefold(), match_id.strip())
        value = (self.fixture_iddaa_event_ids or {}).get(key)
        if not isinstance(value, str):
            return None
        candidate = value.strip()
        return candidate if candidate and len(candidate) <= 80 and all(
            char.isascii() and (char.isalnum() or char in "-_") for char in candidate
        ) else None

    def lookup(self, fixture: object) -> dict[str, float] | None:
        """Find odds only by exact sport/provider/provider-issued match ID."""
        sport = getattr(fixture, "sport", None)
        provider = getattr(fixture, "provider", None)
        match_id = getattr(fixture, "provider_match_id", None)
        if not all(isinstance(value, str) and value.strip() for value in (sport, provider, match_id)):
            return None
        key = (sport.strip().casefold(), provider.strip().casefold(), match_id.strip())
        markets = self.fixtures.get(key)
        return dict(markets) if markets is not None else None


class IddaaOddsStore:
    """Loads a fresh, manually supplied iddaa.com snapshot without guessing fixture identity."""

    MAX_AGE = timedelta(minutes=15)

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def load_optional(self, *, now: datetime | None = None) -> IddaaOddsSnapshot | None:
        if not self.path.exists():
            return None
        try:
            if self.path.stat().st_size > 2_000_000:
                raise DataValidationError("iddaa.com oran dosyası 2 MB sınırını aşıyor.")
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except DataValidationError:
            raise
        except (OSError, json.JSONDecodeError) as exc:
            raise DataValidationError("iddaa.com oran dosyası okunamadı veya JSON biçimi geçersiz.") from exc

        if (
            not isinstance(payload, dict)
            or isinstance(payload.get("schema_version"), bool)
            or payload.get("schema_version") != 1
        ):
            raise DataValidationError("iddaa.com oran dosyası schema_version=1 olmalıdır.")
        bookmaker = payload.get("bookmaker")
        if not isinstance(bookmaker, str) or bookmaker.strip().casefold() != "iddaa.com":
            raise DataValidationError("Oran kaynağı iddaa.com olarak belirtilmelidir.")

        raw_captured_at = payload.get("captured_at")
        if not isinstance(raw_captured_at, str):
            raise DataValidationError("captured_at saat dilimli ISO-8601 metni olmalıdır.")
        try:
            captured_at = datetime.fromisoformat(raw_captured_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise DataValidationError("captured_at ISO-8601 biçiminde değil.") from exc
        if captured_at.tzinfo is None or captured_at.utcoffset() is None:
            raise DataValidationError("captured_at saat dilimi içermelidir.")
        captured_at = captured_at.astimezone(timezone.utc)

        reference = now if now is not None else datetime.now(timezone.utc)
        if not isinstance(reference, datetime):
            raise DataValidationError("now datetime olmalıdır.")
        if reference.tzinfo is None or reference.utcoffset() is None:
            raise DataValidationError("iddaa.com oran doğrulaması için now saat dilimli olmalıdır.")
        reference = reference.astimezone(timezone.utc)
        if captured_at > reference + timedelta(minutes=5):
            raise DataValidationError("iddaa.com oran snapshot zamanı gelecekte.")
        if reference - captured_at > self.MAX_AGE:
            raise DataValidationError("iddaa.com oran snapshot süresi dolmuş; en fazla 15 dakikalık veri kabul edilir.")

        rows = payload.get("fixtures")
        if not isinstance(rows, list) or len(rows) > 2000:
            raise DataValidationError("fixtures alanı 0-2000 kayıtlık bir liste olmalıdır.")

        parsed: dict[tuple[str, str, str], dict[str, float]] = {}
        parsed_mbs: dict[tuple[str, str, str], int] = {}
        market_pattern = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                raise DataValidationError(f"iddaa.com fixtures[{index}] nesne olmalıdır.")
            sport, provider, match_id = (
                row.get("sport"), row.get("provider"), row.get("provider_match_id")
            )
            if not isinstance(sport, str) or sport not in {"football", "basketball"}:
                raise DataValidationError(f"iddaa.com fixtures[{index}].sport geçersiz.")
            if not isinstance(provider, str) or not provider.strip():
                raise DataValidationError(f"iddaa.com fixtures[{index}].provider eksik.")
            if not isinstance(match_id, str) or not match_id.strip():
                raise DataValidationError(f"iddaa.com fixtures[{index}].provider_match_id eksik.")
            key = (sport.casefold(), provider.strip().casefold(), match_id.strip())
            if key in parsed:
                raise DataValidationError(f"iddaa.com snapshot içinde aynı sağlayıcı maç kimliği iki kez var: {match_id}.")

            raw_mbs = row.get("mbs")
            if isinstance(raw_mbs, bool) or not isinstance(raw_mbs, int) or raw_mbs not in {1, 2}:
                raise DataValidationError(
                    f"iddaa.com fixtures[{index}].mbs yalnızca doğrulanmış 1 veya 2 olabilir."
                )

            raw_markets = row.get("markets")
            if not isinstance(raw_markets, dict) or not raw_markets:
                raise DataValidationError(f"iddaa.com fixtures[{index}].markets boş veya geçersiz.")
            clean_markets: dict[str, float] = {}
            for market, raw_odds in raw_markets.items():
                if not isinstance(market, str) or not market_pattern.fullmatch(market):
                    raise DataValidationError(f"iddaa.com fixtures[{index}] pazar adı geçersiz.")
                if isinstance(raw_odds, bool):
                    raise DataValidationError(f"iddaa.com fixtures[{index}] oranı sayısal olmalıdır.")
                try:
                    odds = float(raw_odds)
                except (TypeError, ValueError, OverflowError) as exc:
                    raise DataValidationError(f"iddaa.com fixtures[{index}] oranı sayısal değil.") from exc
                if not math.isfinite(odds) or odds <= 1.0 or odds > 10000.0:
                    raise DataValidationError(f"iddaa.com fixtures[{index}] decimal oranı 1-10000 aralığında olmalıdır.")
                clean_markets[market] = odds
            parsed[key] = clean_markets
            parsed_mbs[key] = raw_mbs

        return IddaaOddsSnapshot(
            bookmaker="iddaa.com",
            captured_at=captured_at,
            fixtures=parsed,
            mbs_one_verified=bool(parsed_mbs) and all(value == 1 for value in parsed_mbs.values()),
            fixture_mbs=parsed_mbs,
        )
