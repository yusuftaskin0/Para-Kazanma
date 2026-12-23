"""Transparent, fail-closed data-quality scoring for V8.0.

The score is deterministic and auditable. Missing optional advanced metrics
(xG, PPDA, corners, confirmed lineups) are not treated as blockers; the
75/100 minimum quality threshold and provider-identity gate remain mandatory.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Mapping

from ..config import DEFAULT_MIN_DATA_QUALITY
from ..errors import DataValidationError, IdentityError
from ..schemas import DataQuality, Fixture


@dataclass(frozen=True, slots=True)
class TeamHistoryQuality:
    matches: int
    latest_match_at: datetime | None
    scored_mean: float | None
    conceded_mean: float | None
    scored_std: float | None = None
    conceded_std: float | None = None
    weighted_scored_mean: float | None = None
    weighted_conceded_mean: float | None = None
    home_scored_mean: float | None = None
    home_conceded_mean: float | None = None
    home_matches: int = 0
    away_scored_mean: float | None = None
    away_conceded_mean: float | None = None
    away_matches: int = 0
    home_win_rate: float | None = None
    away_win_rate: float | None = None


def _aware(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise DataValidationError(f"{field} saat dilimi içeren datetime olmalıdır.")
    return value.astimezone(timezone.utc)


def _valid_nonnegative_number(value: Any) -> bool:
    if isinstance(value, bool) or value is None:
        return False
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return False
    return number >= 0 and number == number and number not in (float("inf"), float("-inf"))


def _history(value: TeamHistoryQuality | Mapping[str, Any], label: str) -> TeamHistoryQuality:
    if isinstance(value, TeamHistoryQuality):
        result = value
    elif isinstance(value, Mapping):
        result = TeamHistoryQuality(
            matches=value.get("matches", 0),
            latest_match_at=value.get("latest_match_at", value.get("latest_date")),
            scored_mean=value.get("scored_mean"),
            conceded_mean=value.get("conceded_mean"),
            scored_std=value.get("scored_std"),
            conceded_std=value.get("conceded_std"),
            weighted_scored_mean=value.get("weighted_scored_mean"),
            weighted_conceded_mean=value.get("weighted_conceded_mean"),
            home_scored_mean=value.get("home_scored_mean"),
            home_conceded_mean=value.get("home_conceded_mean"),
            home_matches=value.get("home_matches", 0),
            away_scored_mean=value.get("away_scored_mean"),
            away_conceded_mean=value.get("away_conceded_mean"),
            away_matches=value.get("away_matches", 0),
            home_win_rate=value.get("home_win_rate"),
            away_win_rate=value.get("away_win_rate"),
        )
    else:
        raise DataValidationError(f"{label} geçmiş özeti geçersiz.")
    if isinstance(result.matches, bool) or not isinstance(result.matches, int) or result.matches < 0:
        raise DataValidationError(f"{label} maç sayısı negatif olmayan tam sayı olmalıdır.")
    if result.latest_match_at is not None:
        _aware(result.latest_match_at, f"{label}.latest_match_at")
    for field_name in ("home_matches", "away_matches"):
        count = getattr(result, field_name)
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise DataValidationError(f"{label}.{field_name} negatif olmayan tam sayı olmalıdır.")
    for field_name in ("home_win_rate", "away_win_rate"):
        rate = getattr(result, field_name)
        if rate is not None:
            if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not 0.0 <= float(rate) <= 1.0:
                raise DataValidationError(f"{label}.{field_name} 0-1 aralığında olmalıdır.")
    return result


def _history_sample_points(matches: int) -> int:
    if matches >= 8:
        return 12
    if matches >= 5:
        return 9
    if matches >= 3:
        return 5
    return 0


def _freshness_points(latest: datetime | None, now: datetime) -> int:
    if latest is None:
        return 0
    age_hours = (now - _aware(latest, "latest_match_at")).total_seconds() / 3600
    if age_hours < 0:
        return 0
    if age_hours <= 60 * 24:
        return 8
    if age_hours <= 120 * 24:
        return 5
    if age_hours <= 180 * 24:
        return 2
    return 0


def assess_data_quality(
    fixture: Fixture,
    home_history: TeamHistoryQuality | Mapping[str, Any],
    away_history: TeamHistoryQuality | Mapping[str, Any],
    *,
    source_fetched_at: datetime,
    now: datetime | None = None,
    independently_verified: bool = False,
    minimum_score: int = DEFAULT_MIN_DATA_QUALITY,
) -> DataQuality:
    """Score fixture and team data on 0-100; eligibility requires >=75.

    Point allocation:
      provider identity 15; fixture completeness 10; history sample 24;
      history freshness 16; statistical completeness 20; source freshness 10;
      independent corroboration 5.
    """
    if not isinstance(fixture, Fixture):
        raise DataValidationError("fixture, doğrulanmış Fixture olmalıdır.")
    if isinstance(minimum_score, bool) or not isinstance(minimum_score, int) or not 75 <= minimum_score <= 100:
        raise DataValidationError("minimum_score 75-100 arasında tam sayı olmalıdır.")
    current = _aware(now or datetime.now(timezone.utc), "now")
    fetched = _aware(source_fetched_at, "source_fetched_at")
    home = _history(home_history, "home")
    away = _history(away_history, "away")

    notes: list[str] = []
    breakdown: dict[str, int] = {}

    # The Fixture schema itself requires these values; repeat the guard at
    # the scoring boundary so corrupted/deserialized inputs fail closed.
    identity_ok = all((
        isinstance(fixture.provider, str) and bool(fixture.provider.strip()),
        isinstance(fixture.provider_match_id, str) and bool(fixture.provider_match_id.strip()),
    ))
    if not identity_ok:
        raise IdentityError("Gerçek sağlayıcı maç kimliği olmadan kalite hesaplanamaz.")
    breakdown["provider_identity"] = 15

    fixture_fields = all((
        bool(fixture.home_name.strip()),
        bool(fixture.away_name.strip()),
        bool(fixture.competition.strip()),
        fixture.kickoff.tzinfo is not None and fixture.kickoff.utcoffset() is not None,
    ))
    breakdown["fixture_completeness"] = 10 if fixture_fields else 0
    if not fixture_fields:
        notes.append("Fikstür alanları eksik.")

    sample = _history_sample_points(home.matches) + _history_sample_points(away.matches)
    breakdown["history_sample"] = sample
    if home.matches < 3:
        notes.append(f"Ev sahibi geçmiş örneği yetersiz: {home.matches}.")
    if away.matches < 3:
        notes.append(f"Deplasman geçmiş örneği yetersiz: {away.matches}.")

    freshness = _freshness_points(home.latest_match_at, current) + _freshness_points(away.latest_match_at, current)
    breakdown["history_freshness"] = freshness
    if home.latest_match_at is None or away.latest_match_at is None:
        notes.append("Takımlardan en az birinin son maç tarihi eksik.")

    statistics = 0
    for label, history in (("Ev sahibi", home), ("Deplasman", away)):
        if _valid_nonnegative_number(history.scored_mean) and _valid_nonnegative_number(history.conceded_mean):
            statistics += 6
        else:
            notes.append(f"{label} atılan/yenen sayı veya gol ortalaması eksik/geçersiz.")
        if (
            history.scored_std is not None and _valid_nonnegative_number(history.scored_std)
            and history.conceded_std is not None and _valid_nonnegative_number(history.conceded_std)
        ):
            statistics += 4
        else:
            notes.append(f"{label} standart sapma verileri eksik.")
    breakdown["statistical_completeness"] = statistics

    source_age_hours = (current - fetched).total_seconds() / 3600
    if source_age_hours < 0:
        source_points = 0
        notes.append("Veri kaynağı zaman damgası gelecekte.")
    elif source_age_hours <= 6:
        source_points = 10
    elif source_age_hours <= 24:
        source_points = 7
    elif source_age_hours <= 72:
        source_points = 4
    else:
        source_points = 0
        notes.append("Veri kaynağı güncelliğini kaybetmiş.")
    breakdown["source_freshness"] = source_points

    verification_points = 5 if independently_verified else 0
    breakdown["independent_verification"] = verification_points
    if not independently_verified:
        notes.append("Bağımsız ikinci kaynak doğrulaması bulunmuyor.")

    score = sum(breakdown.values())
    hard_failures: list[str] = []
    if source_age_hours < 0 or source_age_hours > 24 * 7:
        hard_failures.append("Kaynak verisi 7 günden eski veya zaman damgası geçersiz.")
    if not fixture_fields:
        hard_failures.append("Fikstür bütünlüğü doğrulanamadı.")
    if home.matches < 3:
        hard_failures.append(f"Ev sahibi için en az 3 tamamlanmış geçmiş maç gerekli (mevcut: {home.matches}).")
    if away.matches < 3:
        hard_failures.append(f"Deplasman için en az 3 tamamlanmış geçmiş maç gerekli (mevcut: {away.matches}).")

    eligible = score >= minimum_score and not hard_failures
    if score < minimum_score:
        notes.append(f"Kalite puanı eşik altında: {score}/{minimum_score}.")
    notes.extend(hard_failures)
    return DataQuality(
        score=score,
        eligible=eligible,
        notes=tuple(notes),
        breakdown=breakdown,
    )
