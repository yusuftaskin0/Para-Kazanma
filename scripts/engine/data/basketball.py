"""Basketball fixture, result and team-history ingestion for V8.0."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Any, Iterable, Mapping

from ..errors import DataSourceError, DataValidationError
from ..schemas import Fixture
from ..validation import parse_aware_datetime, provider_match_id

PROVIDER_NAME = "SportScore"
_FINISHED = {"finished", "ft", "full_time", "full-time", "ended", "completed"}


def _first(record: Mapping[str, Any], keys: tuple[str, ...]) -> Any:
    for key in keys:
        value = record.get(key)
        if value is not None and value != "":
            return value
    return None


def _name(value: Any) -> str | None:
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, Mapping):
        candidate = _first(value, ("name", "title", "short_name", "shortName"))
        return str(candidate).strip() if candidate is not None else None
    return None


def _time(value: Any) -> datetime:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        stamp = float(value)
        if stamp > 10_000_000_000:
            stamp /= 1000.0
        try:
            return datetime.fromtimestamp(stamp, tz=timezone.utc)
        except (OverflowError, OSError, ValueError) as exc:
            raise DataValidationError("Basketbol maç zamanı geçersiz.") from exc
    return parse_aware_datetime(value, "kickoff")


def _integer_score(value: Any, field: str) -> int:
    if isinstance(value, bool) or value is None:
        raise DataValidationError(f"{field} geçerli tam sayı skor olmalıdır.")
    try:
        parsed = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DataValidationError(f"{field} geçerli tam sayı skor olmalıdır.") from exc
    if str(value).strip() not in {str(parsed), f"{parsed}.0"} or parsed < 0:
        raise DataValidationError(f"{field} negatif olmayan tam sayı olmalıdır.")
    return parsed


@dataclass(frozen=True, slots=True)
class BasketballResult:
    fixture: Fixture
    home_score: int
    away_score: int
    status: str
    verified_at: datetime

    def __post_init__(self) -> None:
        if self.fixture.sport != "basketball":
            raise DataValidationError("Basketbol sonucu basketbol fikstürüne ait olmalıdır.")
        if self.home_score < 0 or self.away_score < 0:
            raise DataValidationError("Basketbol skoru negatif olamaz.")
        if self.home_score == self.away_score:
            raise DataValidationError("Tamamlanmış basketbol maçında beraberlik skoru kabul edilmez.")
        if self.status != "finished":
            raise DataValidationError("Sonuç yalnızca tamamlanmış maç için kaydedilebilir.")
        if self.verified_at.tzinfo is None or self.verified_at.utcoffset() is None:
            raise DataValidationError("verified_at saat dilimi içermelidir.")


class BasketballDataService:
    """Normalizes SportScore basketball data; never fabricates match identity."""

    def __init__(self, client: Any, provider: str = PROVIDER_NAME):
        if not isinstance(provider, str) or not provider.strip():
            raise ValueError("provider boş olamaz.")
        self.client = client
        self.provider = provider.strip()

    @staticmethod
    def normalize_fixture(raw: Mapping[str, Any], provider: str = PROVIDER_NAME) -> Fixture:
        if not isinstance(raw, Mapping):
            raise DataValidationError("Basketbol fikstür kaydı nesne olmalıdır.")
        match_id = provider_match_id(raw)
        home = _name(_first(raw, ("home", "home_team", "homeTeam", "home_name", "homeName")))
        away = _name(_first(raw, ("away", "away_team", "awayTeam", "away_name", "awayName")))
        teams = raw.get("teams")
        if isinstance(teams, Mapping):
            home = home or _name(teams.get("home"))
            away = away or _name(teams.get("away"))
        competition = _name(_first(raw, ("competition", "league", "tournament", "competition_name", "league_name")))
        kickoff = _first(raw, ("kickoff", "start_time", "startTime", "date", "datetime", "timestamp", "time"))
        if not home or not away:
            raise DataValidationError("Basketbol takımlarının adları eksik.")
        if not competition:
            raise DataValidationError("Basketbol ligi/organizasyonu eksik.")
        if kickoff is None:
            raise DataValidationError("Basketbol maç başlama zamanı eksik.")
        return Fixture(
            sport="basketball", home_name=home, away_name=away,
            competition=competition, kickoff=_time(kickoff), provider=provider,
            provider_match_id=match_id, source_payload=dict(raw),
        )

    def normalize_many(self, rows: Iterable[Mapping[str, Any]]) -> list[Fixture]:
        if not isinstance(rows, Iterable) or isinstance(rows, (str, bytes, Mapping)):
            raise DataValidationError("Basketbol fikstür listesi geçersiz.")
        fixtures: list[Fixture] = []
        seen: set[str] = set()
        for row in rows:
            fixture = self.normalize_fixture(row, self.provider)
            if fixture.identity not in seen:
                seen.add(fixture.identity)
                fixtures.append(fixture)
        return fixtures

    def fixtures(self, start_date: date | str, end_date: date | str,
                 status: str = "upcoming", limit_per_day: int = 100) -> list[Fixture]:
        if status not in {"upcoming", "live", "finished"}:
            raise ValueError("status upcoming, live veya finished olmalıdır.")
        try:
            rows = self.client.get_fixtures_range(
                sport="basketball", start_date=start_date, end_date=end_date,
                status=status, limit_per_day=limit_per_day,
            )
            resolver = getattr(self.client, "resolve_fixture_identities", None)
            if callable(resolver):
                rows = resolver("basketball", rows)
        except Exception as exc:
            raise DataSourceError(f"SportScore basketbol fikstür isteği başarısız: {type(exc).__name__}: {str(exc)[:220]}") from exc
        return self.normalize_many(rows)

    def upcoming(self, start_date: date | str, end_date: date | str,
                 limit_per_day: int = 100) -> list[Fixture]:
        return self.fixtures(start_date, end_date, "upcoming", limit_per_day)

    def finished(self, start_date: date | str, end_date: date | str,
                 limit_per_day: int = 100) -> list[BasketballResult]:
        fixtures = self.fixtures(start_date, end_date, "finished", limit_per_day)
        results: list[BasketballResult] = []
        for fixture in fixtures:
            raw = fixture.source_payload
            status = _first(raw, ("status", "match_status", "matchStatus"))
            if isinstance(status, Mapping):
                status = _first(status, ("name", "short", "type"))
            if not isinstance(status, str) or status.strip().lower() not in _FINISHED:
                continue
            score = raw.get("score")
            if isinstance(score, Mapping):
                home = _first(score, ("home", "home_score", "homeScore"))
                away = _first(score, ("away", "away_score", "awayScore"))
            else:
                home = _first(raw, ("home_score", "homeScore", "score_home"))
                away = _first(raw, ("away_score", "awayScore", "score_away"))
            try:
                home_score = _integer_score(home, "home_score")
                away_score = _integer_score(away, "away_score")
                result = BasketballResult(
                    fixture=fixture, home_score=home_score, away_score=away_score,
                    status="finished", verified_at=datetime.now(timezone.utc),
                )
            except DataValidationError:
                continue
            results.append(result)
        return results

    def team_history(self, team_slug: str, limit: int = 20) -> list[dict[str, Any]]:
        if not isinstance(team_slug, str) or not team_slug.strip():
            raise ValueError("team_slug boş olamaz.")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 30:
            raise ValueError("limit 1-30 arasında olmalıdır.")
        try:
            payload = self.client.get_team_matches("basketball", team_slug.strip(), limit)
        except Exception as exc:
            raise DataSourceError(f"SportScore basketbol takım geçmişi isteği başarısız: {type(exc).__name__}: {str(exc)[:220]}") from exc
        if isinstance(payload, list):
            rows = payload
        elif isinstance(payload, Mapping):
            rows = None
            for key in ("matches", "fixtures", "results"):
                if isinstance(payload.get(key), list):
                    rows = payload[key]
                    break
            if rows is None and isinstance(payload.get("data"), Mapping):
                for key in ("matches", "fixtures", "results"):
                    if isinstance(payload["data"].get(key), list):
                        rows = payload["data"][key]
                        break
            if rows is None:
                raise DataSourceError("Basketbol takım geçmişi yanıtında maç listesi yok.")
        else:
            raise DataSourceError("Basketbol takım geçmişi yanıt biçimi geçersiz.")
        return [dict(row) for row in rows if isinstance(row, Mapping)]
