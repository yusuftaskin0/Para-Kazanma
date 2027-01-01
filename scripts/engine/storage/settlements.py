"""Append-only, idempotent settlement of completed match predictions."""
from __future__ import annotations

import fcntl
import json
import math
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import unquote, urlsplit

from ..errors import DataValidationError, PersistenceError
from ..data.football import FootballDataService, FootballResult
from ..data.basketball import BasketballDataService, BasketballResult
from .predictions import PredictionStore


_Result = FootballResult | BasketballResult


def _aware_utc(value: datetime, label: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise DataValidationError(f"{label} saat dilimli tarih olmalıdır.")
    return value.astimezone(timezone.utc)


def _event_key(
    *, sport: str, home: str, away: str, competition: str, kickoff: datetime,
    competition_aliases: Mapping[str, str] | None = None,
) -> tuple[str, str, str, str, str]:
    """Strict cross-endpoint key; only explicit competition aliases are normalized."""
    normalize = lambda value: " ".join(str(value).casefold().split())
    aliases = {
        normalize(key): normalize(value)
        for key, value in (competition_aliases or {}).items()
    }
    normalized_competition = normalize(competition)
    return (
        normalize(sport), normalize(home), normalize(away),
        aliases.get(normalized_competition, normalized_competition),
        _aware_utc(kickoff, "kickoff").isoformat(),
    )


def _event_team_time_key(*, sport: str, home: str, away: str, kickoff: datetime) -> tuple[str, str, str, str]:
    """Exact sport/team-order/kickoff key used only as a unique fallback."""
    normalize = lambda value: " ".join(str(value).casefold().split())
    return (normalize(sport), normalize(home), normalize(away), _aware_utc(kickoff, "kickoff").isoformat())


def _prediction_team_time_key(row: dict[str, Any]) -> tuple[str, str, str, str] | None:
    try:
        return _event_team_time_key(sport=row.get("sport", ""), home=row.get("home_name", ""),
                                    away=row.get("away_name", ""), kickoff=datetime.fromisoformat(row["kickoff"]))
    except (KeyError, TypeError, ValueError, DataValidationError):
        return None


def _fixture_team_time_key(fixture: Any) -> tuple[str, str, str, str] | None:
    try:
        return _event_team_time_key(sport=fixture.sport, home=fixture.home_name,
                                    away=fixture.away_name, kickoff=fixture.kickoff)
    except (AttributeError, TypeError, ValueError, DataValidationError):
        return None


def _raw_team_time_key(sport: str, raw: Any) -> tuple[str, str, str, str] | None:
    if not isinstance(raw, dict):
        return None
    home, away, kickoff = _raw_team_name(raw, "home"), _raw_team_name(raw, "away"), _raw_kickoff(raw)
    if not home or not away or kickoff is None:
        return None
    try:
        return _event_team_time_key(sport=sport, home=home, away=away, kickoff=kickoff)
    except DataValidationError:
        return None


def _source_slug(source: Any, side: str) -> str | None:
    if not isinstance(source, dict):
        return None
    direct = source.get(f"{side}_slug")
    if isinstance(direct, str) and direct.strip():
        return direct.strip().casefold()
    title_side = "homeTeam" if side == "home" else "awayTeam"
    nested = source.get(side) or source.get(f"{side}_team") or source.get(title_side)
    if isinstance(nested, dict):
        value = nested.get("slug") or nested.get("team_slug") or nested.get("teamSlug")
        if isinstance(value, str) and value.strip():
            return value.strip().casefold()
    return None


def _slug_event_key(
    *, sport: str, home_slug: str | None, away_slug: str | None,
    competition_slug: str | None, kickoff: datetime,
) -> tuple[str, str, str, str, str] | None:
    values = (home_slug, away_slug, competition_slug)
    if any(not isinstance(value, str) or not value.strip() for value in values):
        return None
    normalize = lambda value: " ".join(str(value).casefold().split())
    return (
        normalize(sport), normalize(home_slug), normalize(away_slug),
        normalize(competition_slug), _aware_utc(kickoff, "kickoff").isoformat(),
    )


def _prediction_slug_key(row: dict[str, Any]) -> tuple[str, str, str, str, str] | None:
    event = row.get("provider_event")
    if not isinstance(event, dict):
        return None
    try:
        return _slug_event_key(
            sport=row.get("sport", ""), home_slug=event.get("home_slug"),
            away_slug=event.get("away_slug"), competition_slug=event.get("competition_slug"),
            kickoff=datetime.fromisoformat(row["kickoff"]),
        )
    except (KeyError, TypeError, ValueError, DataValidationError):
        return None


def _fixture_slug_key(fixture: Any) -> tuple[str, str, str, str, str] | None:
    source = getattr(fixture, "source_payload", {})
    competition_slug = None
    if isinstance(source, dict):
        competition_slug = source.get("competition_slug") or source.get("league_slug")
        if not isinstance(competition_slug, str) or not competition_slug.strip():
            raw_competition = source.get("competition") or source.get("league")
            if isinstance(raw_competition, dict):
                competition_slug = raw_competition.get("slug")
    try:
        return _slug_event_key(
            sport=fixture.sport,
            home_slug=_source_slug(source, "home"),
            away_slug=_source_slug(source, "away"),
            competition_slug=competition_slug,
            kickoff=fixture.kickoff,
        )
    except (AttributeError, TypeError, DataValidationError):
        return None




def _provider_event_lookup_slug(value: Any) -> str | None:
    """Extract one exact SportScore match-page slug from a slug or URL."""
    if not isinstance(value, str) or not value.strip():
        return None
    candidate = value.strip()
    if "://" in candidate:
        try:
            parts = [part for part in urlsplit(candidate).path.split("/") if part]
        except ValueError:
            return None
        if not parts:
            return None
        candidate = unquote(parts[-1])
    elif "/" in candidate:
        parts = [part for part in candidate.split("/") if part]
        if not parts:
            return None
        candidate = unquote(parts[-1])
    candidate = candidate.strip().casefold()
    if not candidate or len(candidate) > 180:
        return None
    if any(not (char.isascii() and (char.islower() or char.isdigit() or char == "-")) for char in candidate):
        return None
    if candidate.startswith("-") or candidate.endswith("-") or "--" in candidate:
        return None
    return candidate


def _provider_event_slug_key(
    *, sport: Any, lookup_slug: Any, home_slug: Any,
    away_slug: Any, competition_slug: Any,
) -> tuple[str, str, str, str, str] | None:
    slug = _provider_event_lookup_slug(lookup_slug)
    values = (home_slug, away_slug, competition_slug)
    if slug is None or any(not isinstance(value, str) or not value.strip() for value in values):
        return None
    normalize = lambda value: " ".join(str(value).casefold().split())
    return (normalize(sport), slug, normalize(home_slug), normalize(away_slug), normalize(competition_slug))


def _prediction_provider_event_slug_key(prediction: dict[str, Any]) -> tuple[str, str, str, str, str] | None:
    event = prediction.get("provider_event")
    if not isinstance(event, dict):
        return None
    return _provider_event_slug_key(
        sport=prediction.get("sport"),
        lookup_slug=event.get("lookup_slug") or event.get("event_slug"),
        home_slug=event.get("home_slug"),
        away_slug=event.get("away_slug"),
        competition_slug=event.get("competition_slug"),
    )


def _raw_provider_event_slug_key(sport: str, raw: Any) -> tuple[str, str, str, str, str] | None:
    if not isinstance(raw, dict):
        return None
    competition = raw.get("competition") or raw.get("league")
    return _provider_event_slug_key(
        sport=sport,
        lookup_slug=(
            raw.get("provider_event_lookup_slug") or raw.get("lookup_slug")
            or raw.get("event_slug") or raw.get("match_slug")
            or raw.get("url") or raw.get("match_url")
        ),
        home_slug=_source_slug(raw, "home"),
        away_slug=_source_slug(raw, "away"),
        competition_slug=(
            raw.get("competition_slug") or raw.get("league_slug")
            or (competition.get("slug") if isinstance(competition, dict) else None)
        ),
    )


def _fixture_provider_event_slug_key(fixture: Any) -> tuple[str, str, str, str, str] | None:
    source = getattr(fixture, "source_payload", {})
    return _raw_provider_event_slug_key(getattr(fixture, "sport", ""), source)


PROVIDER_EVENT_SLUG_MAX_KICKOFF_DRIFT = timedelta(hours=48)


def _provider_event_slug_identity_compatible(prediction: dict[str, Any], fixture: Any) -> bool:
    """Require an exact event page and exact entity slugs within a 48-hour reschedule window."""
    provider = prediction.get("provider")
    result_provider = getattr(fixture, "provider", None)
    prediction_key = _prediction_provider_event_slug_key(prediction)
    try:
        saved_kickoff = _aware_utc(
            datetime.fromisoformat(str(prediction["kickoff"]).replace("Z", "+00:00")),
            "prediction.kickoff",
        )
        result_kickoff = _aware_utc(fixture.kickoff, "result.kickoff")
    except (KeyError, TypeError, ValueError, DataValidationError, AttributeError):
        return False
    if abs(result_kickoff - saved_kickoff) > PROVIDER_EVENT_SLUG_MAX_KICKOFF_DRIFT:
        return False
    return (
        isinstance(provider, str)
        and isinstance(result_provider, str)
        and provider.strip().casefold() == result_provider.strip().casefold()
        and prediction_key is not None
        and prediction_key == _fixture_provider_event_slug_key(fixture)
    )


def _detail_lookup_request_cost(row: dict[str, Any]) -> int:
    """Count exact SportScore detail requests available on one saved prediction."""
    event = row.get("provider_event")
    event = event if isinstance(event, dict) else {}
    has_id = isinstance(row.get("provider_match_id"), str) and bool(
        row["provider_match_id"].strip()
    )
    has_slug = isinstance(event.get("lookup_slug"), str) and bool(
        event["lookup_slug"].strip()
    )
    return int(has_id) + int(has_slug)


def _bounded_detail_candidates_by_lookup_budget(
    rows: list[dict[str, Any]], request_budget: int, rotation: int = 0
) -> tuple[list[dict[str, Any]], int, int]:
    """Select a fair rotating candidate batch whose actual lookup cost fits the budget."""
    if request_budget < 1 or not rows:
        return [], 0, len(rows)
    count = len(rows)
    start = rotation % count
    selected: list[dict[str, Any]] = []
    used_requests = 0
    for offset in range(count):
        row = rows[(start + offset) % count]
        cost = _detail_lookup_request_cost(row)
        if cost < 1 or used_requests + cost > request_budget:
            continue
        selected.append(row)
        used_requests += cost
        if used_requests == request_budget:
            break
    return selected, used_requests, max(0, len(rows) - len(selected))


def _bounded_detail_candidates(rows: list[dict[str, Any]], limit: int, rotation: int = 0) -> list[dict[str, Any]]:
    """Select a deterministic contiguous rotating window without repeating the prior batch."""
    if limit < 1 or not rows:
        return []
    count = len(rows)
    window = min(limit, count)
    start = rotation % count
    return [rows[(start + index) % count] for index in range(window)]


def _bounded_date_candidates(
    days: list[date],
    limit: int,
    rotation: int,
    recent_count: int = 7,
) -> tuple[list[date], int, int]:
    """Keep recent days hot and rotate the remaining historical result dates."""
    ordered = sorted(set(days))
    if limit < 1 or not ordered:
        return [], 0, len(ordered)
    budget = min(limit, len(ordered))
    recent = min(recent_count, budget)
    recent_days = ordered[-recent:] if recent else []
    older_days = ordered[:-recent] if recent else ordered
    older_budget = max(0, budget - len(recent_days))
    offset = rotation % len(older_days) if older_days and older_budget else 0
    selected_older = [
        older_days[(offset + index) % len(older_days)]
        for index in range(min(older_budget, len(older_days)))
    ]
    selected = sorted(set(recent_days + selected_older))
    return selected, offset, max(0, len(ordered) - len(selected))


def _raw_first(raw: Any, keys: tuple[str, ...]) -> Any:
    if not isinstance(raw, dict):
        return None
    for key in keys:
        value = raw.get(key)
        if value is not None and value != "":
            return value
    return None


def _raw_name(value: Any) -> str | None:
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, dict):
        candidate = _raw_first(value, ("name", "title", "short_name", "shortName"))
        return str(candidate).strip() if candidate is not None else None
    return None


def _raw_team_name(raw: dict[str, Any], side: str) -> str | None:
    aliases = (
        ("home", "home_team", "homeTeam", "home_name", "homeName")
        if side == "home"
        else ("away", "away_team", "awayTeam", "away_name", "awayName")
    )
    name = _raw_name(_raw_first(raw, aliases))
    teams = raw.get("teams")
    if name is None and isinstance(teams, dict):
        name = _raw_name(teams.get(side))
    return name


def _raw_kickoff(raw: dict[str, Any]) -> datetime | None:
    value = _raw_first(
        raw, ("kickoff", "start_time", "startTime", "date", "datetime", "timestamp", "time")
    )
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        stamp = float(value)
        if stamp > 10_000_000_000:
            stamp /= 1000.0
        try:
            return datetime.fromtimestamp(stamp, tz=timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None
    if isinstance(value, datetime):
        try:
            return _aware_utc(value, "provider kickoff")
        except DataValidationError:
            return None
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return _aware_utc(parsed, "provider kickoff")
        except (TypeError, ValueError, DataValidationError):
            return None
    return None


def _raw_event_key(
    sport: str, raw: Any,
    competition_aliases: Mapping[str, str] | None = None,
) -> tuple[str, str, str, str, str] | None:
    if not isinstance(raw, dict):
        return None
    home = _raw_team_name(raw, "home")
    away = _raw_team_name(raw, "away")
    competition = _raw_name(_raw_first(
        raw, ("competition", "league", "tournament", "competition_name", "league_name")
    ))
    kickoff = _raw_kickoff(raw)
    if not home or not away or not competition or kickoff is None:
        return None
    try:
        return _event_key(
            sport=sport, home=home, away=away,
            competition=competition, kickoff=kickoff,
            competition_aliases=competition_aliases,
        )
    except DataValidationError:
        return None


def _raw_slug_event_key(
    sport: str, raw: Any
) -> tuple[str, str, str, str, str] | None:
    if not isinstance(raw, dict):
        return None
    home_slug = _source_slug(raw, "home")
    away_slug = _source_slug(raw, "away")
    competition_slug = (
        raw.get("competition_slug") or raw.get("league_slug")
        or raw.get("competitionSlug") or raw.get("leagueSlug")
    )
    if not isinstance(competition_slug, str) or not competition_slug.strip():
        competition = raw.get("competition") or raw.get("league")
        if isinstance(competition, dict):
            competition_slug = competition.get("slug")
    kickoff = _raw_kickoff(raw)
    if kickoff is None:
        return None
    return _slug_event_key(
        sport=sport, home_slug=home_slug, away_slug=away_slug,
        competition_slug=competition_slug, kickoff=kickoff,
    )


def _raw_provider_id(raw: Any) -> str | None:
    # The "s" URL/summary field is deliberately not treated as an ID.
    value = _raw_first(
        raw, ("id", "match_id", "matchId", "fixture_id", "fixtureId")
    )
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (str, int)):
        candidate = str(value).strip()
        return candidate or None
    return None


def _prediction_event_key(
    row: dict[str, Any],
    competition_aliases: Mapping[str, str] | None = None,
) -> tuple[str, str, str, str, str] | None:
    try:
        return _event_key(
            sport=row.get("sport", ""), home=row.get("home_name", ""),
            away=row.get("away_name", ""), competition=row.get("competition", ""),
            kickoff=datetime.fromisoformat(row["kickoff"]),
            competition_aliases=competition_aliases,
        )
    except (KeyError, TypeError, ValueError, DataValidationError):
        return None


def _raw_result_matches_pending(
    sport: str,
    raw: Any,
    provider_ids: set[str],
    event_keys: set[tuple[str, str, str, str, str]],
    slug_keys: set[tuple[str, str, str, str, str]],
    competition_aliases: Mapping[str, str] | None = None,
) -> bool:
    provider_id = _raw_provider_id(raw)
    if provider_id is not None and provider_id in provider_ids:
        return True
    event_key = _raw_event_key(sport, raw, competition_aliases)
    if event_key is not None and event_key in event_keys:
        return True
    slug_key = _raw_slug_event_key(sport, raw)
    return slug_key is not None and slug_key in slug_keys


def _fixture_sample(fixture: Any) -> dict[str, Any]:
    source = getattr(fixture, "source_payload", {})
    kickoff = getattr(fixture, "kickoff", None)
    return {
        "provider_match_id": getattr(fixture, "provider_match_id", None),
        "home": getattr(fixture, "home_name", None),
        "away": getattr(fixture, "away_name", None),
        "competition": getattr(fixture, "competition", None),
        "kickoff": kickoff.isoformat() if kickoff else None,
        "home_slug": _source_slug(source, "home"),
        "away_slug": _source_slug(source, "away"),
        "competition_slug": (
            source.get("competition_slug") or source.get("league_slug")
            if isinstance(source, dict) else None
        ),
    }


def _detail_fixture(service_type: Any, payload: Any) -> Any | None:
    """Normalize a provider detail event even when it is not finished yet."""
    raw = payload.get("match") if isinstance(payload, dict) else None
    if not isinstance(raw, dict) and isinstance(payload, dict):
        nested = payload.get("data")
        raw = nested.get("match") if isinstance(nested, dict) else None
    if not isinstance(raw, dict):
        return None
    try:
        return service_type.normalize_fixture(raw)
    except (DataValidationError, TypeError, ValueError, KeyError, OverflowError):
        return None


def _detail_result(service_type: Any, payload: Any) -> _Result | None:
    """Convert a provider detail response only when it contains a verified finished score."""
    raw = payload.get("match") if isinstance(payload, dict) else None
    if not isinstance(raw, dict) and isinstance(payload, dict):
        nested = payload.get("data")
        raw = nested.get("match") if isinstance(nested, dict) else None
    if not isinstance(raw, dict):
        return None
    status = raw.get("status") or raw.get("match_status") or raw.get("matchStatus")
    if isinstance(status, dict):
        status = status.get("name") or status.get("short") or status.get("type")
    if not isinstance(status, str) or status.strip().casefold() not in {
        "finished", "ft", "full_time", "full-time", "ended", "completed"
    }:
        return None
    score = raw.get("score")
    if isinstance(score, dict):
        home = score.get("home", score.get("home_score", score.get("homeScore")))
        away = score.get("away", score.get("away_score", score.get("awayScore")))
    else:
        home = raw.get("home_score", raw.get("homeScore", raw.get("score_home")))
        away = raw.get("away_score", raw.get("awayScore", raw.get("score_away")))
    try:
        if isinstance(home, bool) or isinstance(away, bool) or home is None or away is None:
            return None
        home_score, away_score = int(home), int(away)
        if str(home).strip() not in {str(home_score), f"{home_score}.0"}:
            return None
        if str(away).strip() not in {str(away_score), f"{away_score}.0"}:
            return None
        if home_score < 0 or away_score < 0:
            return None
        fixture = service_type.normalize_fixture(raw)
        verified_at = datetime.now(timezone.utc)
        if fixture.sport == "football":
            return FootballResult(fixture, home_score, away_score, "finished", verified_at)
        if home_score == away_score:
            return None
        return BasketballResult(fixture, home_score, away_score, "finished", verified_at)
    except (DataValidationError, TypeError, ValueError, OverflowError):
        return None


def _index_team_history_predictions(
    candidate_predictions: list[dict[str, Any]],
    sport: str,
    *,
    competition_aliases: Mapping[str, str] | None = None,
) -> dict[tuple[str, str, str, str, str], list[dict[str, Any]]]:
    """Index saved predictions by exact sport/team/competition/kickoff identity."""
    index: dict[tuple[str, str, str, str, str], list[dict[str, Any]]] = {}
    for prediction in candidate_predictions:
        if not isinstance(prediction, dict) or prediction.get("sport") != sport:
            continue
        key = _prediction_event_key(prediction, competition_aliases)
        if key is not None:
            index.setdefault(key, []).append(prediction)
    return index


def _team_history_result(
    service_type: Any,
    sport: str,
    raw: Any,
    candidate_predictions: list[dict[str, Any]],
    *,
    competition_aliases: Mapping[str, str] | None = None,
) -> _Result | None:
    """Bind an ID-less team-history row to one unique, previously saved SportScore fixture.

    Team-history widget rows may omit their own match ID. We therefore never
    synthesize an ID: a saved provider-issued ID is reused only after exact
    sport/team/competition/kickoff matching, optional exact slug matching, and
    uniqueness checks against the pending prediction snapshot.
    """
    if not isinstance(raw, dict) or _raw_provider_id(raw) is not None:
        return None
    raw_event_key = _raw_event_key(sport, raw, competition_aliases)
    if raw_event_key is None:
        return None
    raw_slug_key = _raw_slug_event_key(sport, raw)
    matches: dict[tuple[str, str, str], _Result] = {}
    for prediction in candidate_predictions:
        if not isinstance(prediction, dict) or prediction.get("sport") != sport:
            continue
        provider = prediction.get("provider")
        provider_id = prediction.get("provider_match_id")
        fixture_identity = prediction.get("fixture_identity")
        if (
            not isinstance(provider, str)
            or provider.strip().casefold() != "sportscore"
            or isinstance(provider_id, bool)
            or not isinstance(provider_id, (str, int))
            or not str(provider_id).strip()
            or not isinstance(fixture_identity, str)
            or not fixture_identity.strip()
        ):
            continue
        strict_identity_match = (
            _prediction_event_key(prediction, competition_aliases) == raw_event_key
            and (raw_slug_key is None or _prediction_slug_key(prediction) == raw_slug_key)
        )
        event_link_match = (
            _prediction_provider_event_slug_key(prediction) is not None
            and _prediction_provider_event_slug_key(prediction)
            == _raw_provider_event_slug_key(sport, raw)
        )
        if not strict_identity_match and not event_link_match:
            continue

        # Reuse only the immutable provider ID from this exact saved prediction.
        # The event fields and score still pass the normal SportScore parser.
        enriched = dict(raw)
        enriched["id"] = str(provider_id).strip()
        result = _detail_result(service_type, {"match": enriched})
        if result is None:
            continue
        if (
            result.fixture.identity != fixture_identity
            or not (
                _provider_identity_time_compatible(prediction, result.fixture)
                or _provider_event_slug_identity_compatible(prediction, result.fixture)
            )
        ):
            continue
        key = (provider.strip().casefold(), str(provider_id).strip(), fixture_identity)
        matches[key] = result
    if len(matches) != 1:
        return None
    return next(iter(matches.values()))


def _provider_identity_matches(prediction: dict[str, Any], fixture: Any) -> bool:
    """Check exact provider-issued identity, independent of mutable display metadata."""
    provider = prediction.get("provider")
    provider_match_id = prediction.get("provider_match_id")
    return (
        prediction.get("sport") == getattr(fixture, "sport", None)
        and isinstance(provider, str)
        and provider.strip().casefold() == str(getattr(fixture, "provider", "")).strip().casefold()
        and isinstance(provider_match_id, (str, int))
        and not isinstance(provider_match_id, bool)
        and str(provider_match_id) == str(getattr(fixture, "provider_match_id", ""))
        and prediction.get("fixture_identity") == getattr(fixture, "identity", None)
    )


def _provider_identity_time_compatible(
    prediction: dict[str, Any], fixture: Any, *, tolerance: timedelta = timedelta(minutes=5)
) -> bool:
    """A provider ID cannot override a materially rescheduled kickoff."""
    if not _provider_identity_matches(prediction, fixture):
        return False
    try:
        saved = _aware_utc(datetime.fromisoformat(str(prediction["kickoff"])), "prediction.kickoff")
        current = _aware_utc(fixture.kickoff, "result.kickoff")
    except (KeyError, TypeError, ValueError, DataValidationError, AttributeError):
        return False
    return abs(current - saved) <= tolerance


def _event_field_mismatches(prediction: dict[str, Any], fixture: Any) -> list[str]:
    """Expose provider metadata drift without rejecting an exact provider ID."""
    mismatches: list[str] = []
    normalize = lambda value: " ".join(str(value).casefold().split())
    for field, result_value in (
        ("home_name", getattr(fixture, "home_name", "")),
        ("away_name", getattr(fixture, "away_name", "")),
        ("competition", getattr(fixture, "competition", "")),
    ):
        if normalize(prediction.get(field, "")) != normalize(result_value):
            mismatches.append(field)
    try:
        saved = _aware_utc(datetime.fromisoformat(prediction["kickoff"]), "prediction.kickoff")
        current = _aware_utc(fixture.kickoff, "result.kickoff")
        if saved != current:
            mismatches.append("kickoff")
    except (KeyError, TypeError, ValueError, DataValidationError, AttributeError):
        mismatches.append("kickoff")
    return mismatches


def _prediction_matches_fixture(
    prediction: dict[str, Any], fixture: Any, *,
    competition_aliases: Mapping[str, str] | None = None,
) -> bool:
    if _provider_identity_time_compatible(prediction, fixture):
        return True
    try:
        name_key = _event_key(
            sport=prediction.get("sport", ""), home=prediction.get("home_name", ""),
            away=prediction.get("away_name", ""),
            competition=prediction.get("competition", ""),
            kickoff=datetime.fromisoformat(prediction["kickoff"]),
            competition_aliases=competition_aliases,
        )
        result_name_key = _event_key(
            sport=fixture.sport, home=fixture.home_name, away=fixture.away_name,
            competition=fixture.competition, kickoff=fixture.kickoff,
            competition_aliases=competition_aliases,
        )
        if name_key == result_name_key:
            return True
    except (KeyError, TypeError, ValueError, DataValidationError):
        pass
    if _prediction_slug_key(prediction) is not None and _prediction_slug_key(prediction) == _fixture_slug_key(fixture):
        return True
    return _provider_event_slug_identity_compatible(prediction, fixture)


def _market_outcomes(result: _Result, market_keys: Iterable[str] = ()) -> dict[str, bool]:
    home, away = result.home_score, result.away_score
    outcomes: dict[str, bool] = {
        "home_win": home > away,
        "away_win": away > home,
    }
    if result.fixture.sport == "football":
        outcomes["draw"] = home == away
        outcomes["double_chance_1x"] = home >= away
        outcomes["double_chance_x2"] = away >= home
        outcomes["double_chance_12"] = home != away
        outcomes["btts_yes"] = home > 0 and away > 0
        outcomes["btts_no"] = not outcomes["btts_yes"]
        total = home + away
        for line in (1.5, 2.5, 3.5):
            key = str(line).replace(".", "_")
            outcomes[f"over_{key}"] = total > line
            outcomes[f"under_{key}"] = total < line
    else:
        margin = home - away
        for line in (-10.5, -5.5, -3.5, 3.5, 5.5, 10.5):
            key = str(line).replace("-", "minus_").replace(".", "_")
            outcomes[f"home_margin_over_{key}"] = margin > line
        total = home + away
        for line in (210.5, 220.5, 230.5, 240.5):
            key = str(line).replace(".", "_")
            outcomes[f"over_{key}"] = total > line
            outcomes[f"under_{key}"] = total < line
        for market in market_keys:
            if not isinstance(market, str):
                continue
            parts = market.split("_")
            if len(parts) != 3 or parts[0] not in {"over", "under"} or not parts[1].isdigit() or parts[2] not in {"0", "5"}:
                continue
            line = float(f"{parts[1]}.{parts[2]}")
            outcomes[market] = total > line if parts[0] == "over" else total < line
    return outcomes


class SettlementStore:
    """Matches finished provider results to immutable pre-match predictions."""

    def __init__(self, predictions_path: str | Path, settlements_path: str | Path):
        self.predictions = PredictionStore(predictions_path)
        self.path = Path(settlements_path)
        self.last_reconciliation_errors: list[str] = []
        self.last_reconciliation_stats: dict[str, Any] = {}

    def _read_unlocked(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        rows: list[dict[str, Any]] = []
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                for number, line in enumerate(handle, 1):
                    if not line.strip():
                        continue
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise PersistenceError(f"Sonuç dosyası bozuk; satır {number}.") from exc
                    if not isinstance(row, dict) or row.get("status") not in {"SETTLED", "VOID"}:
                        raise PersistenceError(f"Sonuç dosyası şeması geçersiz; satır {number}.")
                    if not isinstance(row.get("prediction_id"), str):
                        raise PersistenceError(f"Sonuç kimliği eksik; satır {number}.")
                    rows.append(row)
        except OSError as exc:
            raise PersistenceError("Sonuç kayıtları okunamadı.") from exc
        return rows

    def list_records(self) -> list[dict[str, Any]]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        try:
            with lock_path.open("a+", encoding="utf-8") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_SH)
                try:
                    return self._read_unlocked()
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        except OSError as exc:
            raise PersistenceError("Sonuç kayıtları güvenli biçimde okunamadı.") from exc

    def _append_once(self, record: dict[str, Any]) -> dict[str, Any]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        try:
            with lock_path.open("a+", encoding="utf-8") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    existing = self._read_unlocked()
                    if any(row["prediction_id"] == record["prediction_id"] for row in existing):
                        raise PersistenceError("Bu tahmin daha önce sonuçlandırılmış; ikinci kayıt engellendi.")
                    payload = json.dumps(record, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
                    fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
                    with os.fdopen(fd, "a", encoding="utf-8") as output:
                        output.write(payload)
                        output.flush()
                        os.fsync(output.fileno())
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        except PersistenceError:
            raise
        except (OSError, TypeError, ValueError) as exc:
            raise PersistenceError("Sonuç kaydı güvenli biçimde yazılamadı.") from exc
        return record

    def settle(
        self, result: _Result, *, settled_at: datetime | None = None,
        competition_aliases: Mapping[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        if not isinstance(result, (FootballResult, BasketballResult)):
            raise DataValidationError("Doğrulanmış FootballResult veya BasketballResult gerekli.")
        fixture = result.fixture
        expected_sport = "football" if isinstance(result, FootballResult) else "basketball"
        if fixture.sport != expected_sport or result.status != "finished":
            raise DataValidationError("Sonuç türü veya maç durumu geçersiz.")
        verified_at = _aware_utc(result.verified_at, "verified_at")
        kickoff = _aware_utc(fixture.kickoff, "kickoff")
        now = _aware_utc(settled_at or datetime.now(timezone.utc), "settled_at")
        if verified_at < kickoff or now < kickoff:
            raise DataValidationError("Maç başlangıcından önce sonuç kesinleştirilemez.")
        if result.home_score < 0 or result.away_score < 0:
            raise DataValidationError("Maç skoru negatif olamaz.")
        if fixture.sport == "basketball" and result.home_score == result.away_score:
            raise DataValidationError("Tamamlanmış basketbol maçında beraberlik olamaz.")

        all_predictions = self.predictions.list_records()

        # A provider event ID may be reused across rescheduled forecasts. Do not
        # let another prediction with a different kickoff veto this result: every
        # candidate is independently checked against the exact provider ID and
        # kickoff tolerance in the matching loop below.

        result_key = _event_key(
            sport=fixture.sport, home=fixture.home_name, away=fixture.away_name,
            competition=fixture.competition, kickoff=kickoff,
            competition_aliases=competition_aliases,
        )
        result_slug_key = _fixture_slug_key(fixture)
        predictions_by_id: dict[str, dict[str, Any]] = {}
        match_methods: dict[str, str] = {}
        match_priority = {
            "provider_identity": 0, "strict_event_fallback": 1,
            "strict_provider_slug_fallback": 2,
            "strict_provider_event_slug_fallback": 3,
        }
        for row in all_predictions:
            prediction_id = row.get("prediction_id")
            if not isinstance(prediction_id, str) or not prediction_id:
                continue
            method = None
            if _provider_identity_time_compatible(row, fixture):
                method = "provider_identity"
            else:
                try:
                    prediction_key = _event_key(
                        sport=row.get("sport", ""), home=row.get("home_name", ""),
                        away=row.get("away_name", ""), competition=row.get("competition", ""),
                        kickoff=datetime.fromisoformat(row["kickoff"]),
                        competition_aliases=competition_aliases,
                    )
                except (KeyError, TypeError, ValueError, DataValidationError):
                    prediction_key = None
                if prediction_key == result_key:
                    method = "strict_event_fallback"
                elif result_slug_key is not None and _prediction_slug_key(row) == result_slug_key:
                    method = "strict_provider_slug_fallback"
                elif _provider_event_slug_identity_compatible(row, fixture):
                    method = "strict_provider_event_slug_fallback"
            if method is None:
                continue

            # Only predictions persisted before the actual match kickoff may be
            # evaluated. Missing, malformed, or post-kickoff recorded_at values
            # fail closed; another later-scheduled forecast cannot block a valid
            # earlier prediction for the same provider-issued event ID.
            try:
                recorded_at = _aware_utc(
                    datetime.fromisoformat(
                        str(row["recorded_at"]).replace("Z", "+00:00")
                    ),
                    "prediction.recorded_at",
                )
            except (KeyError, TypeError, ValueError, DataValidationError):
                recorded_at = None
            if recorded_at is None or recorded_at >= kickoff:
                self.last_reconciliation_stats["post_kickoff_recording_skips"] = (
                    int(self.last_reconciliation_stats.get("post_kickoff_recording_skips", 0) or 0) + 1
                )
                samples = self.last_reconciliation_stats.setdefault(
                    "post_kickoff_recording_skip_samples", []
                )
                if isinstance(samples, list) and len(samples) < 8:
                    samples.append({
                        "prediction_id": prediction_id,
                        "sport": fixture.sport,
                        "provider_match_id": fixture.provider_match_id,
                        "recorded_at": row.get("recorded_at"),
                        "fixture_kickoff": kickoff.isoformat(),
                        "reason": "missing_or_not_before_kickoff",
                    })
                sport_stats = self.last_reconciliation_stats.setdefault(
                    "by_sport", {}
                ).setdefault(fixture.sport, {})
                sport_stats["post_kickoff_recording_skips"] = (
                    int(sport_stats.get("post_kickoff_recording_skips", 0) or 0) + 1
                )
                continue

            previous = match_methods.get(prediction_id)
            if previous is None or match_priority[method] < match_priority[previous]:
                predictions_by_id[prediction_id] = row
                match_methods[prediction_id] = method
        predictions = list(predictions_by_id.values())
        if not predictions:
            return []
        already_settled = {row["prediction_id"] for row in self.list_records()}
        result_rows: list[dict[str, Any]] = []
        for prediction in predictions:
            # Re-running daily reconciliation is safe: an existing settlement
            # or VOID record is left untouched and is not duplicated.
            if prediction["prediction_id"] in already_settled:
                continue
            if prediction.get("sport") != fixture.sport:
                raise DataValidationError("Tahmin ve sonuç spor türleri eşleşmiyor.")
            pred_kickoff = _aware_utc(datetime.fromisoformat(prediction["kickoff"]), "prediction.kickoff")
            if verified_at < pred_kickoff or now < pred_kickoff:
                raise DataValidationError(
                    "Sonuç, tahmin kaydındaki maç başlama zamanından önce doğrulanamaz."
                )
            prediction_key = _event_key(
                sport=prediction.get("sport", ""), home=prediction.get("home_name", ""),
                away=prediction.get("away_name", ""), competition=prediction.get("competition", ""),
                kickoff=pred_kickoff, competition_aliases=competition_aliases,
            )
            result_key = _event_key(
                sport=fixture.sport, home=fixture.home_name, away=fixture.away_name,
                competition=fixture.competition, kickoff=kickoff,
                competition_aliases=competition_aliases,
            )
            match_method = match_methods[prediction["prediction_id"]]
            identity_match = (
                match_method == "provider_identity"
                and _provider_identity_time_compatible(prediction, fixture)
            )
            if not identity_match and prediction_key != result_key:
                slug_match = (
                    match_method == "strict_provider_slug_fallback"
                    and _prediction_slug_key(prediction) is not None
                    and _prediction_slug_key(prediction) == _fixture_slug_key(fixture)
                )
                event_link_match = (
                    match_method == "strict_provider_event_slug_fallback"
                    and _provider_event_slug_identity_compatible(prediction, fixture)
                )
                if not slug_match and not event_link_match:
                    raise DataValidationError("Tahmin ve sonuç takımları, ligi veya başlama zamanı eşleşmiyor.")
            probs = prediction.get("probabilities")
            if not isinstance(probs, dict):
                raise PersistenceError("Tahmin kaydında olasılık haritası eksik.")
            actual = _market_outcomes(result, probs.keys())
            evaluated = {market: {"probability": float(probability), "outcome": actual[market]}
                         for market, probability in probs.items() if market in actual}
            brier = None
            if evaluated:
                brier = sum((item["probability"] - float(item["outcome"])) ** 2 for item in evaluated.values()) / len(evaluated)
                if not math.isfinite(brier):
                    raise PersistenceError("Brier skoru hesaplanamadı.")
            row = {
                "schema_version": 1,
                "prediction_id": prediction["prediction_id"],
                "fixture_identity": prediction["fixture_identity"],
                "result_fixture_identity": fixture.identity,
                "identity_match_method": match_method,
                "prediction_provider_match_id": prediction.get("provider_match_id"),
                "result_provider_match_id": fixture.provider_match_id,
                "provider_identity_verified": identity_match,
                "event_field_mismatches": _event_field_mismatches(prediction, fixture),
                "sport": fixture.sport,
                "status": "SETTLED",
                "settled_at": now.isoformat(),
                "verified_at": verified_at.isoformat(),
                "result_source": fixture.provider,
                "result_status": "finished",
                "home_score": result.home_score,
                "away_score": result.away_score,
                "actual_outcomes": actual,
                "evaluated_markets": evaluated,
                "brier_score_mean_markets": brier,
            }
            result_rows.append(self._append_once(row))
        return result_rows

    def void(self, prediction_id: str, reason: str, *, voided_at: datetime | None = None) -> dict[str, Any]:
        if not isinstance(prediction_id, str) or not prediction_id.strip():
            raise DataValidationError("prediction_id boş olamaz.")
        if not isinstance(reason, str) or not reason.strip():
            raise DataValidationError("VOID işlemi için açıklama zorunludur.")
        predictions = self.predictions.list_records()
        if not any(row["prediction_id"] == prediction_id for row in predictions):
            raise DataValidationError("VOID edilecek tahmin kaydı bulunamadı.")
        now = _aware_utc(voided_at or datetime.now(timezone.utc), "voided_at")
        return self._append_once({
            "schema_version": 1, "prediction_id": prediction_id,
            "status": "VOID", "voided_at": now.isoformat(),
            "reason": reason.strip(),
        })

    def reconcile(
        self, results: Iterable[_Result], *, settled_at: datetime | None = None,
        competition_aliases: Mapping[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        """Settle all matching predictions; repeated runs remain idempotent per prediction."""
        if isinstance(results, (str, bytes)):
            raise DataValidationError("Sonuçlar liste/iterable olmalıdır.")
        created: list[dict[str, Any]] = []
        for result in results:
            created.extend(self.settle(
                result, settled_at=settled_at, competition_aliases=competition_aliases
            ))
        return created

    def reconcile_provider(
        self, client: Any, start_date: Any, end_date: Any, *,
        limit_per_day: int = 100, settled_at: datetime | None = None,
        competition_aliases: Mapping[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        """Reconcile result feeds, then verify unmatched past predictions by provider detail ID/slug."""
        self.last_reconciliation_errors = []
        reference_time = _aware_utc(settled_at or datetime.now(timezone.utc), "settled_at")

        def _date_bound(value: Any, field: str) -> date:
            if isinstance(value, datetime):
                if value.tzinfo is None or value.utcoffset() is None:
                    raise DataValidationError(f"{field} timezone-aware olmalıdır.")
                return value.astimezone(timezone.utc).date()
            if isinstance(value, date):
                return value
            if isinstance(value, str):
                try:
                    return date.fromisoformat(value[:10])
                except ValueError as exc:
                    raise DataValidationError(f"{field} YYYY-MM-DD olmalıdır.") from exc
            raise DataValidationError(f"{field} geçerli bir tarih olmalıdır.")

        result_window_start = _date_bound(start_date, "start_date")
        result_window_end = _date_bound(end_date, "end_date")
        if result_window_end < result_window_start:
            raise DataValidationError("Sonuç sorgu tarih aralığı ters olamaz.")

        predictions = self.predictions.list_records()
        existing_settlements = self.list_records()
        settled_prediction_ids = {row["prediction_id"] for row in existing_settlements}
        self.last_reconciliation_stats = {
            "window_start": str(start_date), "window_end": str(end_date),
            "pending_past_kickoff_predictions": 0, "provider_raw_records": 0,
            "provider_relevant_records": 0,
            "provider_irrelevant_records_skipped_before_identity_resolution": 0,
            "feed_date_queries": 0,
            "feed_date_candidates": 0,
            "feed_date_deferred": 0,
            "feed_date_budget": 0,
            "team_feed_query_candidates": 0,
            "team_feed_queries": 0,
            "team_feed_deferred_queries": 0,
            "team_feed_failed_queries": 0,
            "team_feed_rows_seen": 0,
            "team_history_query_candidates": 0,
            "team_history_queries": 0,
            "team_history_deferred_queries": 0,
            "team_history_failed_queries": 0,
            "team_history_rows_seen": 0,
            "team_history_parseable_finished_rows": 0,
            "team_history_identity_mismatch_rows": 0,
            "team_history_finished_rows_with_score_pair": 0,
            "team_history_finished_rows_without_score_pair": 0,
            "team_history_finished_rows_missing_event_key": 0,
            "team_history_finished_rows_without_exact_candidates": 0,
            "team_history_finished_rows_with_exact_candidates_unresolved": 0,
            "team_history_finished_rows_with_event_slug_candidates": 0,
            "team_history_finished_rows_with_event_slug_resolved": 0,
            "team_history_finished_rows_with_event_slug_unresolved": 0,
            "team_history_finished_kickoff_min": None,
            "team_history_finished_kickoff_max": None,
            "team_history_row_status_counts": {},
            "team_history_row_samples": [],
            "team_history_identity_mismatch_samples": [],
            "team_history_verified_results": 0,
            "team_history_results_added": 0,
            "accepted_finished_feed_results": 0,
            "accepted_finished_detail_results": 0,
            "accepted_finished_results": 0,
            "duplicate_finished_result_event_records": 0,
            "matched_prediction_fixtures": 0,
            "strict_event_fallback_fixtures": 0,
            "unmatched_finished_results": 0, "past_predictions_without_result": 0,
            "matched_but_not_settled": 0, "unsettled_past_predictions": 0,
            "strict_provider_slug_fallback_fixtures": 0,
            "strict_provider_event_slug_fallback_fixtures": 0,
            "detail_lookup_attempted": 0, "detail_lookup_candidate_count": 0,
            "detail_lookup_rows_attempted": 0, "detail_lookup_matched": 0,
            "detail_lookup_deferred_predictions": 0,
            "detail_lookup_not_finished": 0, "detail_lookup_mismatch": 0,
            "detail_lookup_rescheduled": 0, "detail_nonstarted_statuses": 0,
            "detail_status_conflicts": 0,
            "detail_lookup_failed": 0, "settlement_validation_errors": 0,
            "post_kickoff_recording_skips": 0,
            "post_kickoff_recording_skip_samples": [],
            "settled_predictions": 0, "by_sport": {},
        }
        all_results: list[_Result] = []
        pending_prediction_ids_by_sport: dict[str, set[str]] = {}
        matched_prediction_ids_by_sport: dict[str, set[str]] = {}
        lookup_method = getattr(client, "get_match_details", None)

        for sport, service_type in (("football", FootballDataService), ("basketball", BasketballDataService)):
            sport_predictions = [
                row for row in predictions
                if row.get("sport") == sport
                and row.get("prediction_id") not in settled_prediction_ids
                and isinstance(row.get("kickoff"), str)
                and _aware_utc(datetime.fromisoformat(row["kickoff"]), "prediction.kickoff") <= reference_time
            ]
            pending_prediction_ids_by_sport[sport] = {
                row["prediction_id"] for row in sport_predictions
                if isinstance(row.get("prediction_id"), str)
            }
            pending_provider_ids = {
                str(row.get("provider_match_id")).strip()
                for row in sport_predictions
                if isinstance(row.get("provider_match_id"), (str, int))
                and not isinstance(row.get("provider_match_id"), bool)
                and str(row.get("provider_match_id")).strip()
            }
            pending_event_keys = {
                key for row in sport_predictions
                if (key := _prediction_event_key(row, competition_aliases)) is not None
            }
            pending_slug_keys = {
                key for row in sport_predictions
                if (key := _prediction_slug_key(row)) is not None
            }
            raw_count = 0
            relevant_count = 0
            irrelevant_skipped = 0
            feed_date_queries = 0
            feed_dates_queried: list[str] = []
            feed_date_candidate_count = 0
            feed_date_deferred = 0
            feed_date_budget = 14
            feed_date_rotation_offset = 0
            team_feed_candidate_count = 0
            team_feed_queries = 0
            team_feed_deferred = 0
            team_feed_failed = 0
            team_feed_rows_seen = 0
            team_feed_error_samples: list[dict[str, str]] = []
            detail_results_added = 0
            feed_result_count = 0
            detail_attempted = detail_matched = detail_not_finished = detail_mismatch = detail_failed = 0
            detail_rows_attempted = 0
            detail_rescheduled = detail_nonstarted_statuses = detail_status_conflicts = 0
            detail_queue_exhausted = False
            detail_candidates: list[dict[str, Any]] = []
            detail_status_text_counts: dict[str, int] = {}
            detail_status_conflict_samples: list[dict[str, Any]] = []
            detail_lookup_samples: list[dict[str, Any]] = []
            team_history_query_candidates: list[dict[str, Any]] = []
            team_history_predictions_by_slug: dict[str, list[dict[str, Any]]] = {}
            team_history_queries = 0
            team_history_deferred = 0
            team_history_failed = 0
            team_history_rows_seen = 0
            team_history_parseable_finished_rows = 0
            team_history_identity_mismatch_rows = 0
            team_history_finished_rows_with_score_pair = 0
            team_history_finished_rows_without_score_pair = 0
            team_history_finished_rows_missing_event_key = 0
            team_history_finished_rows_without_exact_candidates = 0
            team_history_finished_rows_with_exact_candidates_unresolved = 0
            team_history_finished_rows_with_event_slug_candidates = 0
            team_history_finished_rows_with_event_slug_resolved = 0
            team_history_finished_rows_with_event_slug_unresolved = 0
            team_history_finished_kickoff_min: datetime | None = None
            team_history_finished_kickoff_max: datetime | None = None
            team_history_row_status_counts: dict[str, int] = {}
            team_history_row_samples: list[dict[str, Any]] = []
            team_history_identity_mismatch_samples: list[dict[str, Any]] = []
            team_history_verified_results = 0
            team_history_results_added = 0
            team_history_error_samples: list[dict[str, str]] = []
            feed_identity_diagnostics = {
                "exact_team_kickoff_matches": 0,
                "same_teams_same_competition": 0,
                "same_teams_same_competition_within_5min": 0,
                "same_teams_any_competition": 0,
                "samples": [],
            }
            diagnostic_pairs: set[tuple[str, str]] = set()
            # Index immutable predictions by exact ordered team names once.
            # The former raw-feed diagnostic scanned every pending prediction
            # for every provider row (O(results * predictions)); this keeps
            # the same exact comparison semantics while reducing the scan to
            # only predictions for the same ordered team pair.
            def _normalize_identity_name(value: Any) -> str:
                return " ".join(str(value).casefold().split())

            predictions_by_team_pair: dict[tuple[str, str], list[dict[str, Any]]] = {}
            for prediction in sport_predictions:
                pair = (
                    _normalize_identity_name(prediction.get("home_name", "")),
                    _normalize_identity_name(prediction.get("away_name", "")),
                )
                predictions_by_team_pair.setdefault(pair, []).append(prediction)

            # Supplement capped global daily feeds with bounded team-specific
            # requests. Only provider-issued team slugs from immutable prediction
            # metadata are eligible; every returned event still passes the same
            # exact identity and finished-score validation below.
            configured_team_feed_budget = getattr(
                client, "MAX_TEAM_FEED_QUERIES_PER_SPORT", 0
            )
            if (
                isinstance(configured_team_feed_budget, bool)
                or not isinstance(configured_team_feed_budget, int)
                or configured_team_feed_budget < 0
            ):
                configured_team_feed_budget = 0
            team_feed_query_budget = min(90, configured_team_feed_budget)
            team_feed_candidates: list[dict[str, str]] = []
            seen_team_feed_candidates: set[tuple[str, str]] = set()
            for prediction in sport_predictions:
                if str(prediction.get("provider") or "SportScore").strip().casefold() != "sportscore":
                    continue
                event = prediction.get("provider_event")
                if not isinstance(event, dict):
                    continue
                try:
                    kickoff = _aware_utc(
                        datetime.fromisoformat(str(prediction["kickoff"])),
                        "prediction.kickoff",
                    )
                except (KeyError, TypeError, ValueError, DataValidationError):
                    continue
                feed_date = kickoff.date().isoformat()
                if not str(start_date) <= feed_date <= str(end_date):
                    continue
                for side in ("home", "away"):
                    team_slug = event.get(f"{side}_slug")
                    if not isinstance(team_slug, str) or not team_slug.strip():
                        continue
                    normalized_slug = team_slug.strip().casefold()
                    candidate_key = (feed_date, normalized_slug)
                    if candidate_key in seen_team_feed_candidates:
                        continue
                    seen_team_feed_candidates.add(candidate_key)
                    team_feed_candidates.append({
                        "feed_date": feed_date,
                        "team_slug": normalized_slug,
                    })
            team_feed_candidate_count = len(team_feed_candidates)
            team_feed_rotation_slot = (
                reference_time.toordinal() * 4 + reference_time.hour // 6
            )
            selected_team_feed_candidates = _bounded_detail_candidates(
                team_feed_candidates,
                team_feed_query_budget,
                team_feed_rotation_slot * team_feed_query_budget,
            )
            team_feed_deferred = max(
                0, team_feed_candidate_count - len(selected_team_feed_candidates)
            )

            class CountingClient:
                def get_fixtures_range(inner_self, **kwargs: Any) -> Any:
                    nonlocal raw_count, feed_date_queries, team_feed_queries
                    nonlocal team_feed_rows_seen, team_feed_failed
                    if not sport_predictions:
                        return []

                    range_start = str(kwargs.get("start_date", ""))
                    range_end = str(kwargs.get("end_date", ""))
                    pending_dates: set[date] = set()
                    for prediction in sport_predictions:
                        try:
                            kickoff = _aware_utc(
                                datetime.fromisoformat(str(prediction["kickoff"])),
                                "prediction.kickoff",
                            )
                        except (KeyError, TypeError, ValueError, DataValidationError):
                            continue
                        day = kickoff.date()
                        day_text = day.isoformat()
                        if range_start <= day_text <= range_end:
                            pending_dates.add(day)

                    nonlocal feed_date_candidate_count, feed_date_deferred
                    nonlocal feed_date_budget, feed_date_rotation_offset
                    feed_date_candidate_count = len(pending_dates)
                    configured_feed_date_budget = getattr(
                        client, "MAX_RESULT_FEED_DAYS_PER_SPORT", 14
                    )
                    if (
                        isinstance(configured_feed_date_budget, bool)
                        or not isinstance(configured_feed_date_budget, int)
                        or configured_feed_date_budget < 1
                    ):
                        configured_feed_date_budget = 14
                    feed_date_budget = min(30, configured_feed_date_budget)
                    rotation_slot = reference_time.toordinal() * 4 + reference_time.hour // 6
                    selected_dates, feed_date_rotation_offset, feed_date_deferred = _bounded_date_candidates(
                        sorted(pending_dates),
                        feed_date_budget,
                        rotation_slot,
                    )

                    rows: list[dict[str, Any]] = []
                    seen_provider_ids: set[str] = set()

                    def append_unique_rows(candidate_rows: Any) -> int:
                        if not isinstance(candidate_rows, list):
                            raise DataValidationError(
                                "SportScore finished feed list biçiminde olmalıdır."
                            )
                        added = 0
                        for raw_row in candidate_rows:
                            provider_id = _raw_provider_id(raw_row)
                            if provider_id is not None and provider_id in seen_provider_ids:
                                continue
                            if provider_id is not None:
                                seen_provider_ids.add(provider_id)
                            rows.append(raw_row)
                            added += 1
                        return added

                    for feed_day in selected_dates:
                        feed_date = feed_day.isoformat()
                        daily_kwargs = dict(kwargs)
                        daily_kwargs["start_date"] = feed_date
                        daily_kwargs["end_date"] = feed_date
                        daily_rows = client.get_fixtures_range(**daily_kwargs)
                        feed_date_queries += 1
                        feed_dates_queried.append(feed_date)
                        append_unique_rows(daily_rows)

                    # A global per-day results page can be dominated by unrelated
                    # high-volume competitions. Query selected known teams directly
                    # for their exact match date. These requests are bounded and
                    # rotated across six-hour reconciliation runs to avoid starving
                    # the backlog or creating unbounded provider traffic.
                    for candidate in selected_team_feed_candidates:
                        targeted_kwargs = dict(kwargs)
                        targeted_kwargs["start_date"] = candidate["feed_date"]
                        targeted_kwargs["end_date"] = candidate["feed_date"]
                        targeted_kwargs["team"] = candidate["team_slug"]
                        try:
                            targeted_rows = client.get_fixtures_range(**targeted_kwargs)
                            team_feed_queries += 1
                            team_feed_rows_seen += (
                                len(targeted_rows) if isinstance(targeted_rows, list) else 0
                            )
                            append_unique_rows(targeted_rows)
                        except Exception as exc:
                            team_feed_failed += 1
                            if len(team_feed_error_samples) < 5:
                                team_feed_error_samples.append({
                                    "feed_date": candidate["feed_date"],
                                    "team_slug": candidate["team_slug"],
                                    "error": f"{type(exc).__name__}: {str(exc)[:140]}",
                                })
                            continue

                    if isinstance(rows, list):
                        raw_count += len(rows)
                        for raw in rows:
                            raw_home = _raw_team_name(raw, "home") if isinstance(raw, dict) else None
                            raw_away = _raw_team_name(raw, "away") if isinstance(raw, dict) else None
                            raw_comp = _raw_name(_raw_first(raw, ("competition", "league", "tournament", "competition_name", "league_name"))) if isinstance(raw, dict) else None
                            raw_time = _raw_kickoff(raw) if isinstance(raw, dict) else None
                            if not raw_home or not raw_away:
                                continue
                            raw_pair = (
                                _normalize_identity_name(raw_home),
                                _normalize_identity_name(raw_away),
                            )
                            for prediction in predictions_by_team_pair.get(raw_pair, ()):
                                if raw_pair != (
                                    _normalize_identity_name(prediction.get("home_name", "")),
                                    _normalize_identity_name(prediction.get("away_name", "")),
                                ):
                                    continue
                                prediction_id = str(prediction.get("prediction_id", ""))
                                raw_id = _raw_provider_id(raw) or f"{_normalize_identity_name(raw_home)}|{_normalize_identity_name(raw_away)}|{raw_time}"
                                pair = (prediction_id, raw_id)
                                if pair in diagnostic_pairs:
                                    continue
                                diagnostic_pairs.add(pair)
                                feed_identity_diagnostics["same_teams_any_competition"] += 1
                                competition_matches = bool(raw_comp) and _normalize_identity_name(raw_comp) == _normalize_identity_name(prediction.get("competition", ""))
                                if competition_matches:
                                    feed_identity_diagnostics["same_teams_same_competition"] += 1
                                if raw_time is None:
                                    continue
                                prediction_time = _raw_kickoff({"kickoff": prediction.get("kickoff")})
                                if prediction_time is None:
                                    continue
                                delta_seconds = abs((raw_time - prediction_time).total_seconds())
                                if delta_seconds == 0:
                                    feed_identity_diagnostics["exact_team_kickoff_matches"] += 1
                                if competition_matches and delta_seconds <= 300:
                                    feed_identity_diagnostics["same_teams_same_competition_within_5min"] += 1
                                if len(feed_identity_diagnostics["samples"]) < 10 and delta_seconds <= 86400:
                                    feed_identity_diagnostics["samples"].append({
                                        "prediction_id": prediction_id, "result_provider_id": _raw_provider_id(raw),
                                        "home": raw_home, "away": raw_away, "result_competition": raw_comp,
                                        "prediction_competition": prediction.get("competition"),
                                        "result_kickoff": raw_time.isoformat(), "prediction_kickoff": prediction_time.isoformat(),
                                        "kickoff_delta_minutes": round(delta_seconds / 60, 2),
                                    })
                    return rows
                def resolve_fixture_identities(inner_self, requested_sport: str, rows: Any) -> Any:
                    nonlocal relevant_count, irrelevant_skipped
                    if not isinstance(rows, list):
                        return []
                    candidates = [
                        row for row in rows
                        if _raw_result_matches_pending(
                            requested_sport, row, pending_provider_ids,
                            pending_event_keys, pending_slug_keys, competition_aliases,
                        )
                    ]
                    relevant_count += len(candidates)
                    irrelevant_skipped += max(0, len(rows) - len(candidates))
                    resolver = getattr(client, "resolve_fixture_identities", None)
                    return resolver(requested_sport, candidates) if callable(resolver) else candidates

            try:
                results = service_type(CountingClient()).finished(
                    start_date, end_date, limit_per_day=limit_per_day
                )
                feed_result_count = len(results)
                result_ids = {item.fixture.identity for item in results}
                all_results.extend(results)

                # Some SportScore feeds expose a different event ID than the one used
                # by the upcoming feed. Resolve only already-started, still-pending
                # predictions by their original provider ID or saved event URL slug.
                if callable(lookup_method):
                    # Detail endpoints are rate-limited. The finished feed remains
                    # authoritative; detail fallbacks are spread across pending
                    # events and capped per sport/run so reconciliation cannot wait
                    # indefinitely behind a long serial request queue.
                    configured_detail_budget = getattr(
                        client, "MAX_DETAIL_LOOKUPS_PER_SPORT", 60
                    )
                    if (
                        isinstance(configured_detail_budget, bool)
                        or not isinstance(configured_detail_budget, int)
                    ):
                        configured_detail_budget = 60
                    detail_lookup_budget = max(1, min(60, configured_detail_budget))
                    # Only SportScore-issued IDs/slugs may be sent to SportScore's
                    # detail endpoint. iddaa.com event IDs belong to a different
                    # namespace; those predictions can still settle via exact
                    # team/competition/kickoff matches in the verified results feed.
                    detail_provider_predictions = [
                        row for row in sport_predictions
                        if str(row.get("provider") or "SportScore").casefold() == "sportscore"
                        and isinstance(row.get("kickoff"), str)
                        and result_window_start <= datetime.fromisoformat(
                            row["kickoff"].replace("Z", "+00:00")
                        ).astimezone(timezone.utc).date() <= result_window_end
                        and not any(
                            _prediction_matches_fixture(
                                row, item.fixture,
                                competition_aliases=competition_aliases,
                            )
                            for item in results
                        )
                    ]
                    detail_skipped_non_sportscore = max(
                        0, len(sport_predictions) - sum(
                            1 for row in sport_predictions
                            if str(row.get("provider") or "SportScore").casefold() == "sportscore"
                        )
                    )
                    # Each pending event consumes one request when it has only
                    # a provider ID or only a page slug, and two when both are
                    # available. Size the row window from the actual candidate set:
                    # legacy rows without saved page slugs can safely use the full
                    # bounded request budget instead of wasting half of it.
                    max_lookups_per_candidate = max(
                        (_detail_lookup_request_cost(row) for row in detail_provider_predictions),
                        default=1,
                    )
                    # Keep batch rotation deterministic while fitting mixed ID-only
                    # and ID+slug rows to the actual request budget.
                    rotation_stride = max(
                        1, detail_lookup_budget // max(1, max_lookups_per_candidate)
                    )
                    rotation_slot = reference_time.toordinal() * 4 + reference_time.hour // 6
                    rotation = rotation_slot * rotation_stride
                    detail_candidates, selected_request_count, detail_deferred = (
                        _bounded_detail_candidates_by_lookup_budget(
                            detail_provider_predictions, detail_lookup_budget, rotation
                        )
                    )
                    for candidate_index, prediction in enumerate(detail_candidates):
                        if detail_queue_exhausted:
                            break
                        if any(
                            _prediction_matches_fixture(
                                prediction, item.fixture,
                                competition_aliases=competition_aliases,
                            )
                            for item in results
                        ):
                            continue
                        event = prediction.get("provider_event")
                        event = event if isinstance(event, dict) else {}
                        provider_id = prediction.get("provider_match_id")
                        lookup_slug = event.get("lookup_slug")
                        lookups: list[tuple[str, str]] = []
                        if sport == "basketball" and isinstance(lookup_slug, str) and lookup_slug.strip():
                            lookups.append(("slug", lookup_slug.strip()))
                            if isinstance(provider_id, str) and provider_id.strip():
                                lookups.append(("id", provider_id.strip()))
                        else:
                            if isinstance(provider_id, str) and provider_id.strip():
                                lookups.append(("id", provider_id.strip()))
                            if isinstance(lookup_slug, str) and lookup_slug.strip():
                                lookups.append(("slug", lookup_slug.strip()))
                        seen_lookup: set[tuple[str, str]] = set()
                        for mode, value in lookups:
                            if detail_attempted >= detail_lookup_budget:
                                break
                            if (mode, value) in seen_lookup:
                                continue
                            seen_lookup.add((mode, value))
                            if len(seen_lookup) == 1:
                                detail_rows_attempted += 1
                            detail_attempted += 1
                            try:
                                kwargs = {"sport": sport, "max_retries": 1, "timeout": 10}
                                if getattr(client, "supports_bounded_detail_wait", False):
                                    kwargs["max_slot_wait"] = 5.0
                                kwargs["match_id" if mode == "id" else "slug"] = value
                                payload = lookup_method(**kwargs)
                            except Exception as exc:
                                if getattr(exc, "defer_remaining_detail_lookups", False):
                                    detail_queue_exhausted = True
                                    detail_deferred += max(0, len(detail_candidates) - candidate_index)
                                    if len(detail_lookup_samples) < 5:
                                        detail_lookup_samples.append({
                                            "prediction_id": prediction.get("prediction_id"),
                                            "lookup_mode": mode, "lookup_candidate": value,
                                            "outcome": "deferred_request_queue",
                                            "error": f"{type(exc).__name__}: {str(exc)[:140]}",
                                        })
                                    break
                                detail_failed += 1
                                if len(detail_lookup_samples) < 5:
                                    detail_lookup_samples.append({
                                        "prediction_id": prediction.get("prediction_id"),
                                        "lookup_mode": mode, "lookup_candidate": value,
                                        "outcome": "request_failed",
                                        "error": f"{type(exc).__name__}: {str(exc)[:140]}",
                                    })
                                continue
                            raw_detail = payload.get("match") if isinstance(payload, dict) else None
                            if not isinstance(raw_detail, dict) and isinstance(payload, dict):
                                nested = payload.get("data")
                                raw_detail = nested.get("match") if isinstance(nested, dict) else None
                            if mode == "slug" and isinstance(raw_detail, dict):
                                # Preserve the exact requested provider page slug on the
                                # parsed fixture. Its team/competition slugs are checked
                                # independently before any time-drift fallback is allowed.
                                raw_detail["provider_event_lookup_slug"] = value
                            raw_status = (
                                raw_detail.get("status") or raw_detail.get("match_status") or raw_detail.get("matchStatus")
                                if isinstance(raw_detail, dict) else None
                            )
                            if isinstance(raw_status, dict):
                                raw_status = raw_status.get("name") or raw_status.get("short") or raw_status.get("type")
                            raw_status_text = raw_detail.get("status_text") if isinstance(raw_detail, dict) else None
                            if isinstance(raw_status_text, str) and raw_status_text.strip():
                                detail_status_text_counts[raw_status_text.strip()] = (
                                    detail_status_text_counts.get(raw_status_text.strip(), 0) + 1
                                )
                            status_normalized = raw_status.strip().casefold() if isinstance(raw_status, str) else ""
                            status_text_normalized = raw_status_text.strip().casefold() if isinstance(raw_status_text, str) else ""
                            finished_markers = {"finished", "ft", "full time", "full-time", "final", "ended", "completed"}
                            if status_text_normalized in finished_markers and status_normalized not in finished_markers:
                                detail_status_conflicts += 1
                                if len(detail_status_conflict_samples) < 3:
                                    detail_status_conflict_samples.append({
                                        "prediction_id": prediction.get("prediction_id"),
                                        "lookup_mode": mode,
                                        "provider_id": raw_detail.get("id") if isinstance(raw_detail, dict) else None,
                                        "status": raw_status,
                                        "status_text": raw_status_text,
                                        "provider_time": raw_detail.get("time") if isinstance(raw_detail, dict) else None,
                                        "provider_home": raw_detail.get("home") if isinstance(raw_detail, dict) else None,
                                        "provider_away": raw_detail.get("away") if isinstance(raw_detail, dict) else None,
                                        "provider_competition": raw_detail.get("competition") if isinstance(raw_detail, dict) else None,
                                        "provider_scores": {
                                            "home": raw_detail.get("home_score"),
                                            "away": raw_detail.get("away_score"),
                                        } if isinstance(raw_detail, dict) else None,
                                    })

                            detail_result = _detail_result(service_type, payload)
                            if detail_result is None:
                                detail_fixture = _detail_fixture(service_type, payload)
                                identity_matches = (
                                    detail_fixture is not None
                                    and _prediction_matches_fixture(
                                        prediction, detail_fixture,
                                        competition_aliases=competition_aliases,
                                    )
                                )
                                if detail_fixture is not None and not identity_matches:
                                    if _provider_identity_matches(prediction, detail_fixture):
                                        mismatches = _event_field_mismatches(prediction, detail_fixture)
                                        if "kickoff" in mismatches:
                                            # Same provider event ID, but a changed kickoff:
                                            # retain it as unresolved/rescheduled, never settle it.
                                            detail_not_finished += 1
                                            detail_rescheduled += 1
                                            status_text_normalized = (
                                                raw_status_text.strip().casefold()
                                                if isinstance(raw_status_text, str) else ""
                                            )
                                            if any(term in status_text_normalized for term in (
                                                "postponed", "delayed", "not started", "to be determined"
                                            )):
                                                detail_nonstarted_statuses += 1
                                            if len(detail_lookup_samples) < 5:
                                                detail_lookup_samples.append({
                                                    "prediction_id": prediction.get("prediction_id"),
                                                    "lookup_mode": mode, "lookup_candidate": value,
                                                    "outcome": "rescheduled_nonfinished_event",
                                                    "status": raw_status, "status_text": raw_status_text,
                                                    "provider_id": detail_fixture.provider_match_id,
                                                    "provider_time": detail_fixture.kickoff.isoformat(),
                                                    "provider_home": detail_fixture.home_name,
                                                    "provider_away": detail_fixture.away_name,
                                                    "provider_competition": detail_fixture.competition,
                                                    "event_field_mismatches": mismatches,
                                                })
                                            continue
                                    detail_mismatch += 1
                                    if len(detail_lookup_samples) < 5:
                                        detail_lookup_samples.append({
                                            "prediction_id": prediction.get("prediction_id"),
                                            "lookup_mode": mode, "lookup_candidate": value,
                                            "outcome": "event_identity_mismatch_before_finish_check",
                                            "status": raw_status, "status_text": raw_status_text,
                                            "provider_id": detail_fixture.provider_match_id,
                                            "provider_time": detail_fixture.kickoff.isoformat(),
                                            "provider_home": detail_fixture.home_name,
                                            "provider_away": detail_fixture.away_name,
                                            "provider_competition": detail_fixture.competition,
                                        })
                                    continue

                                detail_not_finished += 1
                                if _provider_identity_matches(prediction, detail_fixture):
                                    mismatches = _event_field_mismatches(prediction, detail_fixture)
                                    if "kickoff" in mismatches:
                                        detail_rescheduled += 1
                                status_text_normalized = (
                                    raw_status_text.strip().casefold()
                                    if isinstance(raw_status_text, str) else ""
                                )
                                if any(term in status_text_normalized for term in (
                                    "postponed", "delayed", "not started", "to be determined"
                                )):
                                    detail_nonstarted_statuses += 1
                                if len(detail_lookup_samples) < 5:
                                    raw_score = raw_detail.get("score") if isinstance(raw_detail, dict) else None
                                    detail_lookup_samples.append({
                                        "prediction_id": prediction.get("prediction_id"),
                                        "lookup_mode": mode, "lookup_candidate": value,
                                        "outcome": "not_finished_or_invalid_detail",
                                        "status": raw_status,
                                        "status_text": raw_status_text,
                                        "provider_id": detail_fixture.provider_match_id if detail_fixture is not None else (
                                            raw_detail.get("id") if isinstance(raw_detail, dict) else None
                                        ),
                                        "provider_time": detail_fixture.kickoff.isoformat() if detail_fixture is not None else (
                                            raw_detail.get("time") if isinstance(raw_detail, dict) else None
                                        ),
                                        "provider_home": detail_fixture.home_name if detail_fixture is not None else (
                                            raw_detail.get("home") if isinstance(raw_detail, dict) else None
                                        ),
                                        "provider_away": detail_fixture.away_name if detail_fixture is not None else (
                                            raw_detail.get("away") if isinstance(raw_detail, dict) else None
                                        ),
                                        "provider_competition": detail_fixture.competition if detail_fixture is not None else (
                                            raw_detail.get("competition") if isinstance(raw_detail, dict) else None
                                        ),
                                        "provider_scores": {
                                            "home": raw_detail.get("home_score"),
                                            "away": raw_detail.get("away_score"),
                                        } if isinstance(raw_detail, dict) else None,
                                        "event_field_mismatches": (
                                            _event_field_mismatches(prediction, detail_fixture)
                                            if detail_fixture is not None and _provider_identity_matches(prediction, detail_fixture)
                                            else []
                                        ),
                                        "match_keys": sorted(raw_detail.keys())[:30] if isinstance(raw_detail, dict) else [],
                                        "score_keys": sorted(raw_score.keys()) if isinstance(raw_score, dict) else [],
                                    })
                                # If the provider returned the exact saved event but
                                # explicitly did not mark it finished, the alternate
                                # identifier points to the same event and cannot make
                                # its result final. Stop here instead of issuing a
                                # duplicate detail request (often a 404 on stale slugs).
                                # A finished status with incomplete score data may still
                                # use the alternate identifier to recover the score.
                                if identity_matches and status_normalized not in finished_markers:
                                    break
                                continue
                            if not _prediction_matches_fixture(
                                prediction, detail_result.fixture,
                                competition_aliases=competition_aliases,
                            ):
                                detail_mismatch += 1
                                if len(detail_lookup_samples) < 5:
                                    detail_lookup_samples.append({
                                        "prediction_id": prediction.get("prediction_id"),
                                        "lookup_mode": mode, "lookup_candidate": value,
                                        "outcome": "event_identity_mismatch",
                                        "result_event": _fixture_sample(detail_result.fixture),
                                    })
                                continue
                            if detail_result.fixture.identity not in result_ids:
                                results.append(detail_result)
                                result_ids.add(detail_result.fixture.identity)
                                all_results.append(detail_result)
                                detail_results_added += 1
                            detail_matched += 1
                            if len(detail_lookup_samples) < 5:
                                detail_lookup_samples.append({
                                    "prediction_id": prediction.get("prediction_id"),
                                    "lookup_mode": mode, "lookup_candidate": value,
                                    "outcome": "verified_match",
                                    "result_event": _fixture_sample(detail_result.fixture),
                                })
                            break
                        if detail_queue_exhausted:
                            break

                # Last-resort recovery path: SportScore's team-history widget can
                # expose a finished score even when the date feed/detail endpoint is
                # stale. Query only immutable SportScore team slugs, then accept a row
                # only if the complete saved fixture identity matches exactly.
                team_history_supported = callable(
                    getattr(client, "get_team_matches", None)
                )
                history_query_budget = (
                    getattr(client, "MAX_TEAM_HISTORY_QUERIES_PER_SPORT", 30)
                    if team_history_supported else 0
                )
                if (
                    isinstance(history_query_budget, bool)
                    or not isinstance(history_query_budget, int)
                    or history_query_budget < 0
                ):
                    history_query_budget = 45 if team_history_supported else 0
                history_query_budget = min(45, history_query_budget)
                team_history_team_names_by_slug: dict[str, set[str]] = {}
                team_history_prediction_ids_by_slug: dict[str, set[str]] = {}
                eligible_history_predictions: list[dict[str, Any]] = []

                def _append_history_prediction(team_slug: str, prediction: dict[str, Any]) -> None:
                    prediction_id = prediction.get("prediction_id")
                    if isinstance(prediction_id, str) and prediction_id:
                        marker = prediction_id
                    else:
                        marker = f"__object__:{id(prediction)}"
                    seen_ids = team_history_prediction_ids_by_slug.setdefault(team_slug, set())
                    if marker in seen_ids:
                        return
                    seen_ids.add(marker)
                    team_history_predictions_by_slug.setdefault(team_slug, []).append(prediction)

                for prediction in sport_predictions:
                    if not team_history_supported:
                        break
                    if str(prediction.get("provider") or "SportScore").strip().casefold() != "sportscore":
                        continue
                    if not isinstance(prediction.get("kickoff"), str):
                        continue
                    try:
                        prediction_day = _aware_utc(
                            datetime.fromisoformat(str(prediction["kickoff"])),
                            "prediction.kickoff",
                        ).date()
                    except (KeyError, TypeError, ValueError, DataValidationError):
                        continue
                    if not result_window_start <= prediction_day <= result_window_end:
                        continue
                    if any(
                        _prediction_matches_fixture(
                            prediction, item.fixture,
                            competition_aliases=competition_aliases,
                        )
                        for item in results
                    ):
                        continue
                    eligible_history_predictions.append(prediction)
                    event = prediction.get("provider_event")
                    if not isinstance(event, dict):
                        continue
                    # One canonical team slug per fixture is sufficient: the team
                    # history contains the fixture result. This keeps the query set
                    # below the per-sport cap for the normal backlog size.
                    for side in ("home", "away"):
                        raw_slug = event.get(f"{side}_slug")
                        team_name = prediction.get(f"{side}_name")
                        if (
                            not isinstance(raw_slug, str) or not raw_slug.strip()
                            or not isinstance(team_name, str) or not team_name.strip()
                        ):
                            continue
                        team_slug = raw_slug.strip().casefold()
                        normalized_team_name = _normalize_identity_name(team_name)
                        team_history_team_names_by_slug.setdefault(
                            team_slug, set()
                        ).add(normalized_team_name)
                        _append_history_prediction(team_slug, prediction)
                        break

                # Older predictions may lack saved provider_event slugs. They can
                # still be considered by a queried team's history only when one of
                # their exact normalized display names equals the name attached to
                # that provider-issued slug. Final settlement still requires the
                # full exact fixture identity check below (teams, competition,
                # kickoff and/or immutable provider ID); no fuzzy name matching.
                # Index the exact names observed on each provider-issued team slug.
                # The former prediction × slug scan was quadratic for a large backlog.
                team_slugs_by_name: dict[str, set[str]] = {}
                for team_slug, known_names in team_history_team_names_by_slug.items():
                    for normalized_team_name in known_names:
                        team_slugs_by_name.setdefault(normalized_team_name, set()).add(team_slug)

                for prediction in eligible_history_predictions:
                    for side in ("home", "away"):
                        team_name = prediction.get(f"{side}_name")
                        if not isinstance(team_name, str) or not team_name.strip():
                            continue
                        normalized_team_name = _normalize_identity_name(team_name)
                        for team_slug in team_slugs_by_name.get(normalized_team_name, ()):
                            _append_history_prediction(team_slug, prediction)

                team_history_query_candidates = [
                    {"team_slug": slug}
                    for slug in sorted(team_history_predictions_by_slug)
                ]
                history_rotation_slot = (
                    reference_time.toordinal() * 4 + reference_time.hour // 6
                )
                selected_history_candidates = _bounded_detail_candidates(
                    team_history_query_candidates,
                    history_query_budget,
                    history_rotation_slot * max(1, history_query_budget),
                )
                team_history_deferred = max(
                    0, len(team_history_query_candidates) - len(selected_history_candidates)
                )
                team_history_service = service_type(client)
                for history_candidate in selected_history_candidates:
                    team_slug = history_candidate["team_slug"]
                    try:
                        history_rows = team_history_service.team_history(
                            team_slug, limit=30
                        )
                        team_history_queries += 1
                    except Exception as exc:
                        team_history_failed += 1
                        if len(team_history_error_samples) < 5:
                            team_history_error_samples.append({
                                "team_slug": team_slug,
                                "error": f"{type(exc).__name__}: {str(exc)[:140]}",
                            })
                        continue
                    if not isinstance(history_rows, list):
                        team_history_failed += 1
                        if len(team_history_error_samples) < 5:
                            team_history_error_samples.append({
                                "team_slug": team_slug,
                                "error": "Team history response was not a list.",
                            })
                        continue
                    team_history_rows_seen += len(history_rows)
                    candidate_predictions = team_history_predictions_by_slug.get(
                        team_slug, []
                    )
                    # Partition candidates by the exact five-part event identity once.
                    # ID-less history rows then inspect only predictions for their own
                    # sport/team/competition/kickoff key, while duplicates remain together
                    # so ambiguity is still rejected rather than silently resolved.
                    candidate_predictions_by_event_key = _index_team_history_predictions(
                        candidate_predictions,
                        sport,
                        competition_aliases=competition_aliases,
                    )

                    for raw_history_row in history_rows:
                        if isinstance(raw_history_row, dict):
                            raw_status = raw_history_row.get(
                                "status",
                                raw_history_row.get("match_status", raw_history_row.get("matchStatus")),
                            )
                            status_label = (
                                str(raw_status.get("name") or raw_status.get("short") or raw_status.get("type") or "unknown")
                                if isinstance(raw_status, dict) else str(raw_status or "missing")
                            )
                            team_history_row_status_counts[status_label] = (
                                team_history_row_status_counts.get(status_label, 0) + 1
                            )
                            if status_label.strip().casefold() in {
                                "finished", "ft", "full_time", "full-time", "ended", "completed"
                            }:
                                raw_home_score = raw_history_row.get(
                                    "home_score", raw_history_row.get("homeScore", raw_history_row.get("score_home"))
                                )
                                raw_away_score = raw_history_row.get(
                                    "away_score", raw_history_row.get("awayScore", raw_history_row.get("score_away"))
                                )
                                if raw_home_score is not None and raw_away_score is not None:
                                    team_history_finished_rows_with_score_pair += 1
                                else:
                                    team_history_finished_rows_without_score_pair += 1
                                history_kickoff = _raw_kickoff(raw_history_row)
                                if history_kickoff is not None:
                                    if team_history_finished_kickoff_min is None or history_kickoff < team_history_finished_kickoff_min:
                                        team_history_finished_kickoff_min = history_kickoff
                                    if team_history_finished_kickoff_max is None or history_kickoff > team_history_finished_kickoff_max:
                                        team_history_finished_kickoff_max = history_kickoff
                            if len(team_history_row_samples) < 8:
                                team_history_row_samples.append({
                                    "status": status_label,
                                    "keys": sorted(raw_history_row.keys())[:40],
                                    "home": raw_history_row.get("home"),
                                    "away": raw_history_row.get("away"),
                                    "competition": raw_history_row.get("competition"),
                                    "competition_slug": raw_history_row.get("competition_slug"),
                                    "home_slug": raw_history_row.get("home_slug"),
                                    "away_slug": raw_history_row.get("away_slug"),
                                    "url": raw_history_row.get("url"),
                                    "kickoff": raw_history_row.get("kickoff", raw_history_row.get("time")),
                                    "home_score": raw_history_row.get("home_score"),
                                    "away_score": raw_history_row.get("away_score"),
                                    "score": raw_history_row.get("score"),
                                })
                        history_result = _detail_result(
                            service_type, {"match": raw_history_row}
                        )
                        if history_result is None and _raw_provider_id(raw_history_row) is None:
                            raw_event_key = _raw_event_key(
                                sport, raw_history_row, competition_aliases
                            )
                            exact_candidates = (
                                candidate_predictions_by_event_key.get(raw_event_key, [])
                                if raw_event_key is not None else []
                            )
                            raw_event_slug_key = _raw_provider_event_slug_key(
                                sport, raw_history_row
                            )
                            event_slug_candidates = (
                                [
                                    prediction for prediction in candidate_predictions
                                    if _prediction_provider_event_slug_key(prediction)
                                    == raw_event_slug_key
                                ]
                                if raw_event_slug_key is not None else []
                            )
                            # A provider-issued match-page slug is independent evidence.
                            # Do not discard a candidate with an exact immutable event
                            # page merely because display names, league labels, or the
                            # current kickoff differ from the saved pre-match row.
                            # _team_history_result still enforces exact page/team/league
                            # slugs, provider identity, uniqueness, and <=48h kickoff drift.
                            resolver_candidates_by_id = {
                                str(candidate.get("prediction_id") or id(candidate)): candidate
                                for candidate in [*exact_candidates, *event_slug_candidates]
                            }
                            resolver_candidates = list(resolver_candidates_by_id.values())
                            has_exact_history_candidates = bool(exact_candidates)
                            has_event_slug_candidates = bool(event_slug_candidates)
                            is_finished_history_row = False
                            if isinstance(raw_history_row, dict):
                                raw_status_value = raw_history_row.get(
                                    "status",
                                    raw_history_row.get("match_status", raw_history_row.get("matchStatus")),
                                )
                                if isinstance(raw_status_value, dict):
                                    raw_status_value = (
                                        raw_status_value.get("name") or raw_status_value.get("short")
                                        or raw_status_value.get("type")
                                    )
                                is_finished_history_row = (
                                    isinstance(raw_status_value, str)
                                    and raw_status_value.strip().casefold() in {
                                        "finished", "ft", "full_time", "full-time", "ended", "completed"
                                    }
                                )
                            if is_finished_history_row:
                                if raw_event_key is None and not event_slug_candidates:
                                    team_history_finished_rows_missing_event_key += 1
                                elif not exact_candidates and not event_slug_candidates:
                                    team_history_finished_rows_without_exact_candidates += 1
                                if event_slug_candidates:
                                    team_history_finished_rows_with_event_slug_candidates += 1
                            history_result = _team_history_result(
                                service_type,
                                sport,
                                raw_history_row,
                                resolver_candidates,
                                competition_aliases=competition_aliases,
                            )
                            if is_finished_history_row and event_slug_candidates:
                                if history_result is None:
                                    team_history_finished_rows_with_event_slug_unresolved += 1
                                else:
                                    team_history_finished_rows_with_event_slug_resolved += 1
                            if history_result is None and has_exact_history_candidates:
                                team_history_finished_rows_with_exact_candidates_unresolved += 1
                        if history_result is None:
                            continue
                        team_history_parseable_finished_rows += 1
                        matching_predictions = [
                            prediction for prediction in candidate_predictions
                            if _prediction_matches_fixture(
                                prediction, history_result.fixture,
                                competition_aliases=competition_aliases,
                            )
                        ]
                        if not matching_predictions:
                            team_history_identity_mismatch_rows += 1
                            if len(team_history_identity_mismatch_samples) < 8:
                                team_history_identity_mismatch_samples.append({
                                    "history_fixture": _fixture_sample(history_result.fixture),
                                    "candidate_predictions": [
                                        {
                                            "home": row.get("home_name"),
                                            "away": row.get("away_name"),
                                            "competition": row.get("competition"),
                                            "kickoff": row.get("kickoff"),
                                            "provider_match_id": row.get("provider_match_id"),
                                        }
                                        for row in candidate_predictions[:4]
                                    ],
                                })
                            continue
                        if history_result.fixture.identity not in result_ids:
                            team_history_verified_results += 1
                            results.append(history_result)
                            result_ids.add(history_result.fixture.identity)
                            all_results.append(history_result)
                            team_history_results_added += 1

                candidate_ids = {
                    row.get("fixture_identity") for row in sport_predictions
                    if isinstance(row.get("fixture_identity"), str)
                }
                identity_matched_ids: set[str] = set()
                event_matched_ids: set[str] = set()
                slug_matched_ids: set[str] = set()
                event_link_matched_ids: set[str] = set()
                matched_prediction_ids: set[str] = set()
                matched_fixture_ids: set[str] = set()
                matched_result_ids: set[str] = set()
                result_event_keys: set[tuple[str, str, str, str, str]] = set()

                # Build exact-match indexes once. The old nested result/prediction
                # scan repeated several timestamp/name normalizations for every
                # pair; these indexes preserve all strict matching rules while
                # limiting each result to plausible exact-key candidates.
                provider_prediction_index: dict[tuple[str, str], list[int]] = {}
                event_prediction_index: dict[tuple[str, str, str, str, str], list[int]] = {}
                slug_prediction_index: dict[tuple[str, str, str, str, str], list[int]] = {}
                provider_event_slug_prediction_index: dict[tuple[str, str, str, str, str], list[int]] = {}
                for prediction_index, prediction_row in enumerate(sport_predictions):
                    provider_name = prediction_row.get("provider")
                    provider_match_id = prediction_row.get("provider_match_id")
                    if (
                        isinstance(provider_name, str)
                        and isinstance(provider_match_id, (str, int))
                        and not isinstance(provider_match_id, bool)
                    ):
                        provider_key = (provider_name.strip().casefold(), str(provider_match_id))
                        provider_prediction_index.setdefault(provider_key, []).append(prediction_index)
                    event_key = _prediction_event_key(prediction_row, competition_aliases)
                    if event_key is not None:
                        event_prediction_index.setdefault(event_key, []).append(prediction_index)
                    slug_key = _prediction_slug_key(prediction_row)
                    if slug_key is not None:
                        slug_prediction_index.setdefault(slug_key, []).append(prediction_index)
                    event_slug_key = _prediction_provider_event_slug_key(prediction_row)
                    if event_slug_key is not None:
                        provider_event_slug_prediction_index.setdefault(event_slug_key, []).append(prediction_index)

                for item in results:
                    result_fixture = item.fixture
                    result_key = _event_key(
                        sport=result_fixture.sport, home=result_fixture.home_name,
                        away=result_fixture.away_name, competition=result_fixture.competition,
                        kickoff=result_fixture.kickoff,
                        competition_aliases=competition_aliases,
                    )
                    result_event_keys.add(result_key)
                    result_slug_key = _fixture_slug_key(result_fixture)
                    provider_key = (
                        str(getattr(result_fixture, "provider", "")).strip().casefold(),
                        str(getattr(result_fixture, "provider_match_id", "")),
                    )
                    candidate_indexes = set(provider_prediction_index.get(provider_key, ()))
                    candidate_indexes.update(event_prediction_index.get(result_key, ()))
                    if result_slug_key is not None:
                        candidate_indexes.update(slug_prediction_index.get(result_slug_key, ()))
                    result_event_slug_key = _fixture_provider_event_slug_key(result_fixture)
                    if result_event_slug_key is not None:
                        candidate_indexes.update(provider_event_slug_prediction_index.get(result_event_slug_key, ()))
                    for prediction_index in sorted(candidate_indexes):
                        row = sport_predictions[prediction_index]
                        method = None
                        if _provider_identity_time_compatible(row, result_fixture):
                            method = "provider_identity"
                        else:
                            try:
                                prediction_key = _event_key(
                                    sport=row.get("sport", ""), home=row.get("home_name", ""),
                                    away=row.get("away_name", ""), competition=row.get("competition", ""),
                                    kickoff=datetime.fromisoformat(row["kickoff"]),
                                    competition_aliases=competition_aliases,
                                )
                            except (KeyError, TypeError, ValueError, DataValidationError):
                                prediction_key = None
                            if prediction_key == result_key:
                                method = "strict_event_fallback"
                            prediction_slug_key = _prediction_slug_key(row)
                            if (
                                method is None
                                and prediction_slug_key is not None
                                and result_slug_key is not None
                                and prediction_slug_key == result_slug_key
                            ):
                                method = "strict_provider_slug_fallback"
                            if method is None and _provider_event_slug_identity_compatible(row, result_fixture):
                                method = "strict_provider_event_slug_fallback"
                        if method is None:
                            continue
                        prediction_id = row.get("prediction_id")
                        fixture_identity = row.get("fixture_identity")
                        if isinstance(prediction_id, str):
                            matched_prediction_ids.add(prediction_id)
                        if isinstance(fixture_identity, str):
                            matched_fixture_ids.add(fixture_identity)
                            if method == "provider_identity":
                                identity_matched_ids.add(fixture_identity)
                            elif method == "strict_event_fallback":
                                event_matched_ids.add(fixture_identity)
                            elif method == "strict_provider_slug_fallback":
                                slug_matched_ids.add(fixture_identity)
                            elif method == "strict_provider_event_slug_fallback":
                                event_link_matched_ids.add(fixture_identity)
                        matched_result_ids.add(result_fixture.identity)
                unmatched_results = [
                    item for item in results
                    if item.fixture.identity not in matched_result_ids
                ]
                matched_prediction_ids_by_sport[sport] = matched_prediction_ids
                stats = {
                    "pending_past_kickoff_predictions": len(sport_predictions),
                    "provider_raw_records": raw_count,
                    "provider_relevant_records": relevant_count,
                    "provider_irrelevant_records_skipped_before_identity_resolution": irrelevant_skipped,
                    "feed_date_queries": feed_date_queries,
                    "feed_date_candidates": feed_date_candidate_count,
                    "feed_date_deferred": feed_date_deferred,
                    "feed_date_budget": feed_date_budget,
                    "feed_date_rotation_offset": feed_date_rotation_offset,
                    "feed_dates_queried": feed_dates_queried,
                    "team_feed_query_candidates": team_feed_candidate_count,
                    "team_feed_queries": team_feed_queries,
                    "team_feed_deferred_queries": team_feed_deferred,
                    "team_feed_failed_queries": team_feed_failed,
                    "team_feed_rows_seen": team_feed_rows_seen,
                    "team_feed_error_samples": team_feed_error_samples,
                    "team_history_query_candidates": len(team_history_query_candidates),
                    "team_history_queries": team_history_queries,
                    "team_history_deferred_queries": team_history_deferred,
                    "team_history_failed_queries": team_history_failed,
                    "team_history_rows_seen": team_history_rows_seen,
                    "team_history_parseable_finished_rows": team_history_parseable_finished_rows,
                    "team_history_identity_mismatch_rows": team_history_identity_mismatch_rows,
                    "team_history_finished_rows_with_score_pair": team_history_finished_rows_with_score_pair,
                    "team_history_finished_rows_without_score_pair": team_history_finished_rows_without_score_pair,
                    "team_history_finished_rows_missing_event_key": team_history_finished_rows_missing_event_key,
                    "team_history_finished_rows_without_exact_candidates": team_history_finished_rows_without_exact_candidates,
                    "team_history_finished_rows_with_exact_candidates_unresolved": team_history_finished_rows_with_exact_candidates_unresolved,
                    "team_history_finished_rows_with_event_slug_candidates": team_history_finished_rows_with_event_slug_candidates,
                    "team_history_finished_rows_with_event_slug_resolved": team_history_finished_rows_with_event_slug_resolved,
                    "team_history_finished_rows_with_event_slug_unresolved": team_history_finished_rows_with_event_slug_unresolved,
                    "team_history_finished_kickoff_min": (
                        team_history_finished_kickoff_min.isoformat()
                        if team_history_finished_kickoff_min else None
                    ),
                    "team_history_finished_kickoff_max": (
                        team_history_finished_kickoff_max.isoformat()
                        if team_history_finished_kickoff_max else None
                    ),
                    "team_history_row_status_counts": team_history_row_status_counts,
                    "team_history_row_samples": team_history_row_samples,
                    "team_history_identity_mismatch_samples": team_history_identity_mismatch_samples,
                    "team_history_verified_results": team_history_verified_results,
                    "team_history_results_added": team_history_results_added,
                    "team_history_error_samples": team_history_error_samples,
                    "accepted_finished_feed_results": feed_result_count,
                    "accepted_finished_detail_results": detail_results_added,
                    "accepted_finished_results": len(results),
                    "duplicate_finished_result_event_records": max(0, len(results) - len(result_event_keys)),
                    "settlement_validation_errors": 0,
                    "post_kickoff_recording_skips": 0,
                    "identity_matched_prediction_fixtures": len(identity_matched_ids),
                    "strict_event_fallback_fixtures": len(event_matched_ids),
                    "strict_provider_slug_fallback_fixtures": len(slug_matched_ids),
                    "strict_provider_event_slug_fallback_fixtures": len(event_link_matched_ids),
                    "matched_prediction_fixtures": len(matched_fixture_ids),
                    "unmatched_finished_results": len(unmatched_results),
                    "past_predictions_without_result": len(candidate_ids - matched_fixture_ids),
                    "detail_lookup_attempted": detail_attempted,
                    "detail_lookup_budget": detail_lookup_budget if callable(lookup_method) else 0,
                    "detail_lookup_candidate_count": len(detail_candidates) if callable(lookup_method) else 0,
                    "detail_lookup_rows_attempted": detail_rows_attempted if callable(lookup_method) else 0,
                    "detail_lookup_deferred_predictions": detail_deferred if callable(lookup_method) else 0,
                    "detail_lookup_skipped_non_sportscore_predictions": (
                        detail_skipped_non_sportscore if callable(lookup_method) else 0
                    ),
                    "detail_lookup_queue_exhausted": detail_queue_exhausted,
                    "detail_lookup_matched": detail_matched,
                    "detail_lookup_not_finished": detail_not_finished,
                    "detail_lookup_mismatch": detail_mismatch,
                    "detail_lookup_rescheduled": detail_rescheduled,
                    "detail_nonstarted_statuses": detail_nonstarted_statuses,
                    "detail_status_text_counts": detail_status_text_counts,
                    "detail_status_conflicts": detail_status_conflicts,
                    "detail_status_conflict_samples": detail_status_conflict_samples,
                    "detail_lookup_failed": detail_failed,
                    "detail_lookup_samples": detail_lookup_samples,
                    "result_feed_identity_diagnostics": feed_identity_diagnostics,
                    "pending_prediction_samples": [
                        {
                            "provider_match_id": row.get("provider_match_id"),
                            "home": row.get("home_name"), "away": row.get("away_name"),
                            "competition": row.get("competition"), "kickoff": row.get("kickoff"),
                            "provider_event": row.get("provider_event"),
                        } for row in sport_predictions[:3]
                    ],
                    "unmatched_result_samples": [
                        _fixture_sample(item.fixture) for item in unmatched_results[:3]
                    ],
                }
                self.last_reconciliation_stats["by_sport"][sport] = stats
                for key in (
                    "pending_past_kickoff_predictions", "provider_raw_records",
                    "provider_relevant_records",
                    "provider_irrelevant_records_skipped_before_identity_resolution",
                    "feed_date_queries", "feed_date_candidates", "feed_date_deferred",
                    "feed_date_budget",
                    "team_feed_query_candidates", "team_feed_queries",
                    "team_feed_deferred_queries", "team_feed_failed_queries",
                    "team_feed_rows_seen",
                    "team_history_query_candidates", "team_history_queries",
                    "team_history_deferred_queries", "team_history_failed_queries",
                    "team_history_rows_seen", "team_history_verified_results",
                    "team_history_results_added",
                    "accepted_finished_feed_results", "accepted_finished_detail_results",
                    "accepted_finished_results", "duplicate_finished_result_event_records",
                    "matched_prediction_fixtures", "strict_event_fallback_fixtures",
                    "unmatched_finished_results", "past_predictions_without_result",
                    "strict_provider_slug_fallback_fixtures",
                    "strict_provider_event_slug_fallback_fixtures",
                    "detail_lookup_attempted", "detail_lookup_candidate_count",
                    "detail_lookup_rows_attempted", "detail_lookup_matched",
                    "detail_lookup_deferred_predictions",
                    "detail_lookup_not_finished", "detail_lookup_mismatch",
                    "detail_lookup_rescheduled", "detail_nonstarted_statuses",
                    "detail_status_conflicts", "detail_lookup_failed",
                ):
                    self.last_reconciliation_stats[key] += stats[key]
            except Exception as exc:
                message = f"{sport}: {type(exc).__name__}: {str(exc)[:240]}"
                self.last_reconciliation_errors.append(message)
                self.last_reconciliation_stats["by_sport"][sport] = {
                    "pending_past_kickoff_predictions": len(sport_predictions),
                    "provider_raw_records": raw_count,
                    "provider_relevant_records": relevant_count,
                    "provider_irrelevant_records_skipped_before_identity_resolution": irrelevant_skipped,
                    "feed_date_queries": feed_date_queries,
                    "feed_date_candidates": feed_date_candidate_count,
                    "feed_date_deferred": feed_date_deferred,
                    "feed_date_budget": feed_date_budget,
                    "feed_date_rotation_offset": feed_date_rotation_offset,
                    "feed_dates_queried": feed_dates_queried,
                    "team_feed_query_candidates": team_feed_candidate_count,
                    "team_feed_queries": team_feed_queries,
                    "team_feed_deferred_queries": team_feed_deferred,
                    "team_feed_failed_queries": team_feed_failed,
                    "team_feed_rows_seen": team_feed_rows_seen,
                    "team_feed_error_samples": team_feed_error_samples,
                    "team_history_query_candidates": len(team_history_query_candidates),
                    "team_history_queries": team_history_queries,
                    "team_history_deferred_queries": team_history_deferred,
                    "team_history_failed_queries": team_history_failed,
                    "team_history_rows_seen": team_history_rows_seen,
                    "team_history_verified_results": team_history_verified_results,
                    "team_history_results_added": team_history_results_added,
                    "team_history_error_samples": team_history_error_samples,
                    "feed_status": "ERROR",
                    "accepted_finished_feed_results": None,
                    "accepted_finished_detail_results": detail_results_added,
                    "accepted_finished_results": None,
                    "duplicate_finished_result_event_records": None,
                    "settlement_validation_errors": None,
                    "matched_prediction_fixtures": None,
                    "unmatched_finished_results": None, "past_predictions_without_result": None,
                    "detail_lookup_attempted": detail_attempted,
                    "detail_lookup_candidate_count": len(detail_candidates) if callable(lookup_method) else 0,
                    "detail_lookup_rows_attempted": detail_rows_attempted if callable(lookup_method) else 0,
                    "detail_lookup_matched": detail_matched,
                    "detail_lookup_not_finished": detail_not_finished,
                    "detail_lookup_mismatch": detail_mismatch,
                    "detail_lookup_rescheduled": detail_rescheduled,
                    "detail_nonstarted_statuses": detail_nonstarted_statuses,
                    "detail_status_text_counts": detail_status_text_counts,
                    "detail_status_conflicts": detail_status_conflicts,
                    "detail_status_conflict_samples": detail_status_conflict_samples,
                    "detail_lookup_failed": detail_failed,
                }
                for key, value in (
                    ("team_feed_query_candidates", team_feed_candidate_count),
                    ("team_feed_queries", team_feed_queries),
                    ("team_feed_deferred_queries", team_feed_deferred),
                    ("team_feed_failed_queries", team_feed_failed),
                    ("team_feed_rows_seen", team_feed_rows_seen),
                    ("team_history_query_candidates", len(team_history_query_candidates)),
                    ("team_history_queries", team_history_queries),
                    ("team_history_deferred_queries", team_history_deferred),
                    ("team_history_failed_queries", team_history_failed),
                    ("team_history_rows_seen", team_history_rows_seen),
                    ("team_history_parseable_finished_rows", team_history_parseable_finished_rows),
                    ("team_history_identity_mismatch_rows", team_history_identity_mismatch_rows),
                    ("team_history_finished_rows_with_score_pair", team_history_finished_rows_with_score_pair),
                    ("team_history_finished_rows_without_score_pair", team_history_finished_rows_without_score_pair),
                    ("team_history_finished_rows_missing_event_key", team_history_finished_rows_missing_event_key),
                    ("team_history_finished_rows_without_exact_candidates", team_history_finished_rows_without_exact_candidates),
                    ("team_history_finished_rows_with_exact_candidates_unresolved", team_history_finished_rows_with_exact_candidates_unresolved),
                    ("team_history_finished_rows_with_event_slug_candidates", team_history_finished_rows_with_event_slug_candidates),
                    ("team_history_finished_rows_with_event_slug_resolved", team_history_finished_rows_with_event_slug_resolved),
                    ("team_history_finished_rows_with_event_slug_unresolved", team_history_finished_rows_with_event_slug_unresolved),
                    ("team_history_row_status_counts", team_history_row_status_counts),
                    ("team_history_row_samples", team_history_row_samples),
                    ("team_history_identity_mismatch_samples", team_history_identity_mismatch_samples),
                    ("team_history_verified_results", team_history_verified_results),
                    ("team_history_results_added", team_history_results_added),
                    ("detail_lookup_attempted", detail_attempted),
                    ("detail_lookup_candidate_count", len(detail_candidates) if callable(lookup_method) else 0),
                    ("detail_lookup_rows_attempted", detail_rows_attempted if callable(lookup_method) else 0),
                    ("detail_lookup_matched", detail_matched),
                    ("detail_lookup_not_finished", detail_not_finished),
                    ("detail_lookup_mismatch", detail_mismatch),
                    ("detail_lookup_rescheduled", detail_rescheduled),
                    ("detail_nonstarted_statuses", detail_nonstarted_statuses),
                    ("detail_status_conflicts", detail_status_conflicts),
                    ("detail_lookup_failed", detail_failed),
                ):
                    if isinstance(value, dict):
                        aggregate = self.last_reconciliation_stats.setdefault(key, {})
                        if isinstance(aggregate, dict):
                            aggregate.update(value)
                    elif isinstance(value, list):
                        aggregate = self.last_reconciliation_stats.setdefault(key, [])
                        if isinstance(aggregate, list):
                            aggregate.extend(value[:max(0, 8 - len(aggregate))])
                    else:
                        self.last_reconciliation_stats[key] += value
                print(f"V8 settlement reconciliation warning: {message}")

        settled: list[dict[str, Any]] = []
        validation_errors = 0
        validation_errors_by_sport = {"football": 0, "basketball": 0}
        for result in all_results:
            try:
                settled.extend(self.settle(
                    result, settled_at=reference_time,
                    competition_aliases=competition_aliases,
                ))
            except DataValidationError as exc:
                validation_errors += 1
                validation_errors_by_sport[result.fixture.sport] += 1
                self.last_reconciliation_errors.append(
                    f"{result.fixture.sport} {result.fixture.provider_match_id}: {str(exc)[:180]}"
                )
        self.last_reconciliation_stats["settlement_validation_errors"] = validation_errors
        self.last_reconciliation_stats["settled_predictions"] = len(settled)
        newly_settled_ids_by_sport = {
            sport: {
                row["prediction_id"] for row in settled
                if row.get("sport") == sport and isinstance(row.get("prediction_id"), str)
            }
            for sport in ("football", "basketball")
        }
        for sport, stats in self.last_reconciliation_stats["by_sport"].items():
            if stats.get("feed_status") == "ERROR":
                continue
            pending_ids = pending_prediction_ids_by_sport.get(sport, set())
            matched_ids = matched_prediction_ids_by_sport.get(sport, set())
            settled_ids = newly_settled_ids_by_sport.get(sport, set())
            stats["settled_predictions"] = len(settled_ids)
            stats["matched_but_not_settled"] = len(matched_ids - settled_ids)
            stats["unsettled_past_predictions"] = len(pending_ids - settled_ids)
        self.last_reconciliation_stats["matched_but_not_settled"] = sum(
            stats.get("matched_but_not_settled", 0)
            for stats in self.last_reconciliation_stats["by_sport"].values()
            if stats.get("feed_status") != "ERROR"
        )
        self.last_reconciliation_stats["unsettled_past_predictions"] = sum(
            stats.get("unsettled_past_predictions", 0)
            for stats in self.last_reconciliation_stats["by_sport"].values()
            if stats.get("feed_status") != "ERROR"
        )
        for sport, count in validation_errors_by_sport.items():
            if sport in self.last_reconciliation_stats["by_sport"]:
                self.last_reconciliation_stats["by_sport"][sport]["settlement_validation_errors"] = count
        for sport, stats in self.last_reconciliation_stats["by_sport"].items():
            if stats.get("feed_status") == "ERROR":
                stats["settlement_validation_errors"] = validation_errors_by_sport.get(sport, 0)
        return settled
