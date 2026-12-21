"""Football fixture, result and team-history ingestion for V8.0.

This module is deliberately fail-closed: records without a provider-issued
match ID, named teams, competition or timezone-aware kickoff are rejected.
It does not infer IDs from slugs, team names, dates or hashes.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Any, Iterable, Mapping

from ..errors import DataSourceError, DataValidationError, IdentityError
from ..schemas import Fixture
from ..validation import parse_aware_datetime, provider_match_id


PROVIDER_NAME = "SportScore"


def _first(record: Mapping[str, Any], keys: tuple[str, ...]) -> Any:
    for key in keys:
        value = record.get(key)
        if value is not None and value != "":
            return value
    return None


def _nested_name(value: Any) -> str | None:
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, Mapping):
        candidate = _first(value, ("name", "title", "short_name", "shortName"))
        if candidate is not None:
            return str(candidate).strip() or None
    return None


def _kickoff(value: Any) -> datetime:
    # Unix timestamps are accepted only when explicitly numeric.
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        stamp = float(value)
        if stamp > 10_000_000_000:  # milliseconds, not seconds
            stamp /= 1000.0
        try:
            return datetime.fromtimestamp(stamp, tz=timezone.utc)
        except (OverflowError, OSError, ValueError) as exc:
            raise DataValidationError("Başlama zamanı geçerli Unix zamanı değil.") from exc
    return parse_aware_datetime(value, "kickoff")


def _competition_name(record: Mapping[str, Any]) -> str | None:
    raw = _first(record, ("competition", "league", "tournament", "competition_name", "league_name"))
    name = _nested_name(raw)
    return name


@dataclass(frozen=True, slots=True)
class FootballResult:
    fixture: Fixture
    home_score: int
    away_score: int
    status: str
    verified_at: datetime

    def __post_init__(self) -> None:
        if self.home_score < 0 or self.away_score < 0:
            raise DataValidationError("Maç skoru negatif olamaz.")
        if self.status != "finished":
            raise DataValidationError("Sonuç yalnızca tamamlanmış maç için kaydedilebilir.")
        if self.verified_at.tzinfo is None or self.verified_at.utcoffset() is None:
            raise DataValidationError("verified_at saat dilimi içermelidir.")


class FootballDataService:
    """Normalizes SportScore football data into strict V8 domain records."""

    def __init__(self, client: Any, provider: str = PROVIDER_NAME):
        if not provider or not provider.strip():
            raise ValueError("provider boş olamaz.")
        self.client = client
        self.provider = provider.strip()

    @staticmethod
    def normalize_fixture(raw: Mapping[str, Any], provider: str = PROVIDER_NAME) -> Fixture:
        if not isinstance(raw, Mapping):
            raise DataValidationError("Fikstür kaydı nesne olmalıdır.")
        try:
            match_id = provider_match_id(raw)
        except IdentityError:
            raise

        home = _nested_name(_first(raw, ("home", "home_team", "homeTeam", "home_name", "homeName")))
        away = _nested_name(_first(raw, ("away", "away_team", "awayTeam", "away_name", "awayName")))
        if not home or not away:
            teams = raw.get("teams")
            if isinstance(teams, Mapping):
                home = home or _nested_name(teams.get("home"))
                away = away or _nested_name(teams.get("away"))

        competition = _competition_name(raw)
        kickoff_value = _first(raw, ("kickoff", "start_time", "startTime", "date", "datetime", "timestamp", "time"))
        if not home or not away:
            raise DataValidationError("Ev sahibi veya deplasman takımı adı eksik.")
        if not competition:
            raise DataValidationError("Lig/organizasyon adı eksik.")
        if kickoff_value is None:
            raise DataValidationError("Başlama zamanı eksik.")

        return Fixture(
            sport="football",
            home_name=home,
            away_name=away,
            competition=competition,
            kickoff=_kickoff(kickoff_value),
            provider=provider,
            provider_match_id=match_id,
            source_payload=dict(raw),
        )

    def fixtures(
        self, start_date: date | str, end_date: date | str,
        status: str = "upcoming", limit_per_day: int = 100,
    ) -> list[Fixture]:
        if status not in {"upcoming", "live", "finished"}:
            raise ValueError("status upcoming, live veya finished olmalıdır.")
        try:
            rows = self.client.get_fixtures_range(
                sport="football", start_date=start_date, end_date=end_date,
                status=status, limit_per_day=limit_per_day,
            )
            resolver = getattr(self.client, "resolve_fixture_identities", None)
            if callable(resolver):
                rows = resolver("football", rows)
        except Exception as exc:
            raise DataSourceError(f"SportScore futbol fikstür isteği başarısız: {type(exc).__name__}: {str(exc)[:220]}") from exc
        return self.normalize_many(rows)

    def upcoming(self, start_date: date | str, end_date: date | str,
                 limit_per_day: int = 100) -> list[Fixture]:
        return self.fixtures(start_date, end_date, "upcoming", limit_per_day)

    def finished(self, start_date: date | str, end_date: date | str,
                 limit_per_day: int = 100) -> list[FootballResult]:
        fixtures = self.fixtures(start_date, end_date, "finished", limit_per_day)
        results: list[FootballResult] = []
        for fixture in fixtures:
            raw = fixture.source_payload
            raw_status = _first(raw, ("status", "match_status", "matchStatus"))
            if isinstance(raw_status, Mapping):
                raw_status = _first(raw_status, ("name", "short", "type"))
            if not isinstance(raw_status, str) or raw_status.strip().lower() not in {
                "finished", "ft", "full_time", "full-time", "ended", "completed"
            }:
                continue
            score = raw.get("score")
            if isinstance(score, Mapping):
                home_score = _first(score, ("home", "home_score", "homeScore"))
                away_score = _first(score, ("away", "away_score", "awayScore"))
            else:
                home_score = _first(raw, ("home_score", "homeScore", "score_home"))
                away_score = _first(raw, ("away_score", "awayScore", "score_away"))
            if home_score is None or away_score is None:
                continue
            try:
                if isinstance(home_score, bool) or isinstance(away_score, bool):
                    continue
                h, a = int(home_score), int(away_score)
                if str(home_score).strip() not in {str(h), f"{h}.0"}:
                    continue
                if str(away_score).strip() not in {str(a), f"{a}.0"}:
                    continue
                if h < 0 or a < 0:
                    continue
            except (TypeError, ValueError, OverflowError):
                continue
            results.append(FootballResult(
                fixture=fixture, home_score=h, away_score=a,
                status="finished", verified_at=datetime.now(timezone.utc),
            ))
        return results

    def team_history(self, team_slug: str, limit: int = 20) -> list[dict[str, Any]]:
        if not isinstance(team_slug, str) or not team_slug.strip():
            raise ValueError("team_slug boş olamaz.")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 30:
            raise ValueError("limit 1-30 arasında olmalıdır.")
        try:
            payload = self.client.get_team_matches("football", team_slug.strip(), limit)
        except Exception as exc:
            raise DataSourceError(f"SportScore futbol takım geçmişi isteği başarısız: {type(exc).__name__}: {str(exc)[:220]}") from exc
        if isinstance(payload, list):
            rows = payload
        elif isinstance(payload, Mapping):
            rows = None
            for key in ("matches", "fixtures", "results"):
                if isinstance(payload.get(key), list):
                    rows = payload[key]
                    break
            if rows is None and isinstance(payload.get("data"), Mapping):
                nested = payload["data"]
                for key in ("matches", "fixtures", "results"):
                    if isinstance(nested.get(key), list):
                        rows = nested[key]
                        break
            if rows is None:
                raise DataSourceError("Takım geçmişi yanıtında maç listesi bulunamadı.")
        else:
            raise DataSourceError("Takım geçmişi yanıtının biçimi geçersiz.")
        return [dict(row) for row in rows if isinstance(row, Mapping)]

    def normalize_many(self, rows: Iterable[Mapping[str, Any]]) -> list[Fixture]:
        if not isinstance(rows, Iterable) or isinstance(rows, (str, bytes, Mapping)):
            raise DataValidationError("Fikstür listesi yinelenebilir kayıtlar olmalıdır.")
        normalized: list[Fixture] = []
        seen: set[str] = set()
        for row in rows:
            fixture = self.normalize_fixture(row, self.provider)
            if fixture.identity in seen:
                continue
            seen.add(fixture.identity)
            normalized.append(fixture)
        return normalized
