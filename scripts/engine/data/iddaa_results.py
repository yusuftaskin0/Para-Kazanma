"""Strict iddaa.com result-feed adapter for predictions with a verified iddaa event link.

This source supplements SportScore only when the prediction record contains an
iddaa event ID captured by the exact MBS=1 fixture/odds join. Scores are never
matched by team names alone and only explicit terminal status code 6 is accepted.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any, Mapping

from ..data.basketball import BasketballResult
from ..data.football import FootballResult
from ..errors import DataValidationError
from ..schemas import Fixture


TR_TIMEZONE = timezone(timedelta(hours=3))
SPORT_IDS = {"football": 1, "basketball": 2}


def _aware(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _score(value: Any) -> int | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        parsed = int(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if str(value).strip() not in {str(parsed), f"{parsed}.0"} or parsed < 0:
        return None
    return parsed


def _as_date(value: date | str, field: str) -> date:
    if isinstance(value, datetime):
        if value.tzinfo is None or value.utcoffset() is None:
            raise DataValidationError(f"{field} datetime saat dilimli olmalıdır.")
        return value.astimezone(TR_TIMEZONE).date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError as exc:
            raise DataValidationError(f"{field} YYYY-MM-DD olmalıdır.") from exc
    raise DataValidationError(f"{field} date veya ISO tarih olmalıdır.")


def _bounded_result_days(
    days: list[date],
    limit: int,
    rotation: int,
    recent_count: int = 7,
) -> tuple[list[date], int, int]:
    """Keep recent result days current while rotating through older pending dates."""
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


class IddaaComResultsProvider:
    """Normalizes iddaa live-results records without guessing event identity."""

    # The live-results endpoint accepts the current Turkish date and the
    # previous three calendar dates. Older dates return InvalidDate; they must
    # be left to other independently verified result sources.
    MAX_RESULT_LOOKBACK_DAYS = 3

    def __init__(
        self,
        client: Any,
        *,
        max_dates_per_sport: int = 14,
        recent_dates_per_sport: int = 7,
    ):
        if isinstance(max_dates_per_sport, bool) or not isinstance(max_dates_per_sport, int) or max_dates_per_sport < 1:
            raise ValueError("max_dates_per_sport pozitif tam sayı olmalıdır.")
        if isinstance(recent_dates_per_sport, bool) or not isinstance(recent_dates_per_sport, int) or recent_dates_per_sport < 0:
            raise ValueError("recent_dates_per_sport negatif olmayan tam sayı olmalıdır.")
        self.client = client
        self.max_dates_per_sport = max_dates_per_sport
        self.recent_dates_per_sport = min(recent_dates_per_sport, max_dates_per_sport)

    @staticmethod
    def _valid_event_id(raw: Any) -> str | None:
        if isinstance(raw, bool) or not isinstance(raw, (str, int)):
            return None
        value = str(raw).strip()
        if not value or len(value) > 80 or not all(
            char.isascii() and (char.isalnum() or char in "-_")
            for char in value
        ):
            return None
        return value

    @staticmethod
    def _event_id(
        prediction: Mapping[str, Any],
        event_id_links: Mapping[str, str] | None = None,
    ) -> str | None:
        metadata = prediction.get("provider_event")
        if isinstance(metadata, Mapping):
            event_id = IddaaComResultsProvider._valid_event_id(
                metadata.get("iddaa_event_id")
            )
            if event_id is not None:
                return event_id
        if str(prediction.get("provider") or "").strip().casefold() == "iddaa.com":
            event_id = IddaaComResultsProvider._valid_event_id(
                prediction.get("provider_match_id")
            )
            if event_id is not None:
                return event_id
        prediction_id = prediction.get("prediction_id")
        raw_link = (
            event_id_links.get(prediction_id)
            if isinstance(event_id_links, Mapping) and isinstance(prediction_id, str)
            else None
        )
        return IddaaComResultsProvider._valid_event_id(raw_link)

    @staticmethod
    def _event_identity(prediction: Mapping[str, Any]) -> tuple[str, str, str, str] | None:
        kickoff = _aware(prediction.get("kickoff"))
        names = (
            prediction.get("home_name"),
            prediction.get("away_name"),
            prediction.get("competition"),
        )
        if kickoff is None or any(not isinstance(v, str) or not v.strip() for v in names):
            return None
        return (
            " ".join(str(names[0]).casefold().split()),
            " ".join(str(names[1]).casefold().split()),
            " ".join(str(names[2]).casefold().split()),
            kickoff.isoformat(),
        )

    def fetch_for_predictions(
        self,
        predictions: list[dict[str, Any]],
        *,
        start_date: date | str,
        end_date: date | str,
        now: datetime | None = None,
        settled_prediction_ids: set[str] | None = None,
        event_id_links: Mapping[str, str] | None = None,
    ) -> tuple[list[FootballResult | BasketballResult], dict[str, Any]]:
        if not isinstance(predictions, list) or any(not isinstance(row, dict) for row in predictions):
            raise DataValidationError("iddaa sonuçları için tahmin kayıt listesi geçersiz.")
        reference = now or datetime.now(timezone.utc)
        if not isinstance(reference, datetime) or reference.tzinfo is None or reference.utcoffset() is None:
            raise DataValidationError("iddaa sonuç referans zamanı saat dilimli olmalıdır.")
        reference = reference.astimezone(timezone.utc)
        provider_today = reference.astimezone(TR_TIMEZONE).date()
        provider_oldest_day = provider_today - timedelta(
            days=self.MAX_RESULT_LOOKBACK_DAYS
        )
        requested_start = _as_date(start_date, "start_date")
        requested_end = _as_date(end_date, "end_date")
        if requested_end < requested_start:
            raise DataValidationError("iddaa sonuç tarih aralığı ters olamaz.")
        start_day = requested_start - timedelta(days=1)
        end_day = requested_end + timedelta(days=1)
        if (end_day - start_day).days > 92:
            raise DataValidationError("iddaa sonuç sorgu penceresi en fazla 92 gün olabilir.")

        settled_ids = settled_prediction_ids or set()
        pending: dict[tuple[str, str], list[dict[str, Any]]] = {}
        query_days_by_sport: dict[str, set[date]] = {"football": set(), "basketball": set()}
        stats: dict[str, Any] = {
            "status": "SUCCEEDED",
            "eligible_linked_predictions": 0,
            "sidecar_linked_predictions": 0,
            "append_only_ledger_links_available_for_pending_predictions": 0,
            "append_only_ledger_links_redundant_with_inline_id": 0,
            "append_only_ledger_inline_conflicts": 0,
            "append_only_ledger_invalid_ids": 0,
            "unlinked_pending_predictions": 0,
            "pending_predictions_outside_requested_window": 0,
            "result_requests": 0,
            "result_date_candidates_by_sport": {},
            "result_dates_selected_by_sport": {},
            "result_dates_deferred_by_sport": {},
            "result_dates_rotation_offset_by_sport": {},
            "result_request_errors": [],
            "provider_raw_records": 0,
            "matched_event_ids": 0,
            "accepted_finished_results": 0,
            "not_finished_events": 0,
            "invalid_score_events": 0,
            "ambiguous_event_ids": 0,
            "unmatched_finished_results": 0,
            "settled_predictions": 0,
            "provider_history_lookback_days": self.MAX_RESULT_LOOKBACK_DAYS,
            "provider_history_start_date": provider_oldest_day.isoformat(),
            "linked_predictions_outside_provider_history": 0,
            "linked_predictions_outside_provider_history_by_sport": {},
            "result_dates_outside_provider_history_by_sport": {},
        }
        outside_history_prediction_counts = {"football": 0, "basketball": 0}
        outside_history_days = {"football": set(), "basketball": set()}

        for row in predictions:
            prediction_id = row.get("prediction_id")
            if not isinstance(prediction_id, str) or prediction_id in settled_ids:
                continue
            kickoff = _aware(row.get("kickoff"))
            if kickoff is None or kickoff > reference:
                continue
            local_day = kickoff.astimezone(TR_TIMEZONE).date()
            if not start_day <= local_day <= end_day:
                stats["pending_predictions_outside_requested_window"] += 1
                continue
            inline_event_id = self._event_id(row)
            prediction_id = row.get("prediction_id")
            raw_ledger_id = (
                event_id_links.get(prediction_id)
                if isinstance(event_id_links, Mapping) and isinstance(prediction_id, str)
                else None
            )
            ledger_event_id = self._valid_event_id(raw_ledger_id)
            if raw_ledger_id is not None and ledger_event_id is None:
                stats["append_only_ledger_invalid_ids"] += 1
            if ledger_event_id is not None:
                stats["append_only_ledger_links_available_for_pending_predictions"] += 1
                if inline_event_id is not None:
                    if inline_event_id != ledger_event_id:
                        stats["append_only_ledger_inline_conflicts"] += 1
                        continue
                    stats["append_only_ledger_links_redundant_with_inline_id"] += 1

            # Inline metadata is authoritative when present, but it must agree
            # with the independently verified append-only link if both exist.
            # Otherwise use the exact-identity ledger as a fallback.
            event_id = inline_event_id or ledger_event_id
            if event_id is None:
                stats["unlinked_pending_predictions"] += 1
                continue
            if inline_event_id is None:
                stats["sidecar_linked_predictions"] += 1
            sport = row.get("sport")
            if sport not in SPORT_IDS:
                continue
            identity = self._event_identity(row)
            if identity is None:
                continue
            if local_day < provider_oldest_day or local_day > provider_today:
                stats["linked_predictions_outside_provider_history"] += 1
                outside_history_prediction_counts[sport] += 1
                outside_history_days[sport].add(local_day)
                continue
            pending.setdefault((sport, event_id), []).append(row)
            query_days_by_sport[sport].add(local_day)
            stats["eligible_linked_predictions"] += 1

        stats["linked_predictions_outside_provider_history_by_sport"] = {
            sport: count
            for sport, count in outside_history_prediction_counts.items()
            if count
        }
        stats["result_dates_outside_provider_history_by_sport"] = {
            sport: len(days)
            for sport, days in outside_history_days.items()
            if days
        }

        if not pending:
            stats["status"] = (
                "HISTORY_WINDOW_LIMITED"
                if stats["linked_predictions_outside_provider_history"]
                else "NO_LINKED_PENDING_PREDICTIONS"
            )
            return [], stats

        results: list[FootballResult | BasketballResult] = []
        emitted: set[tuple[str, str]] = set()
        for sport in ("football", "basketball"):
            relevant_ids = {
                event_id for (candidate_sport, event_id) in pending
                if candidate_sport == sport
            }
            if not relevant_ids:
                continue
            candidate_days = sorted(query_days_by_sport[sport])
            rotation_slot = reference.date().toordinal() * 4 + reference.hour // 6
            selected_days, rotation_offset, deferred_days = _bounded_result_days(
                candidate_days,
                self.max_dates_per_sport,
                rotation_slot,
                self.recent_dates_per_sport,
            )
            stats["result_date_candidates_by_sport"][sport] = len(candidate_days)
            stats["result_dates_selected_by_sport"][sport] = len(selected_days)
            stats["result_dates_deferred_by_sport"][sport] = deferred_days
            stats["result_dates_rotation_offset_by_sport"][sport] = rotation_offset
            for day in selected_days:
                stats["result_requests"] += 1
                try:
                    raw_events = self.client.get_live_results(SPORT_IDS[sport], day)
                except Exception as exc:
                    stats["result_request_errors"].append(
                        f"{sport} {day.isoformat()}: {type(exc).__name__}: {str(exc)[:160]}"
                    )
                    continue
                if not isinstance(raw_events, Mapping):
                    stats["result_request_errors"].append(
                        f"{sport} {day.isoformat()}: response is not an event-ID mapping"
                    )
                    continue
                for raw_event_id, state in raw_events.items():
                    event_id = str(raw_event_id).strip()
                    event_key = (sport, event_id)
                    candidates = pending.get(event_key)
                    if not candidates:
                        continue
                    stats["provider_raw_records"] += 1
                    if event_key in emitted:
                        continue
                    if not isinstance(state, Mapping):
                        stats["invalid_score_events"] += 1
                        continue
                    status = state.get("s")
                    if isinstance(status, bool) or not isinstance(status, int) or status != 6:
                        stats["not_finished_events"] += 1
                        continue
                    home_state, away_state = state.get("ht"), state.get("at")
                    if not isinstance(home_state, Mapping) or not isinstance(away_state, Mapping):
                        stats["invalid_score_events"] += 1
                        continue
                    home_score = _score(home_state.get("c"))
                    away_score = _score(away_state.get("c"))
                    if home_score is None or away_score is None:
                        stats["invalid_score_events"] += 1
                        continue

                    identities = {
                        self._event_identity(row)
                        for row in candidates
                    }
                    if None in identities or len(identities) != 1:
                        stats["ambiguous_event_ids"] += 1
                        continue
                    prediction = candidates[0]
                    kickoff = _aware(prediction.get("kickoff"))
                    if kickoff is None or reference < kickoff:
                        stats["invalid_score_events"] += 1
                        continue
                    fixture = Fixture(
                        sport=sport,
                        home_name=prediction["home_name"],
                        away_name=prediction["away_name"],
                        competition=prediction["competition"],
                        kickoff=kickoff,
                        provider="iddaa.com",
                        provider_match_id=event_id,
                        source_payload={
                            "source": "iddaa.com:statisticsv2",
                            "iddaa_event_id": event_id,
                            "iddaa_event_link_source": (
                                "prediction_provider_event"
                                if inline_event_id is not None else "append_only_exact_identity_ledger"
                            ),
                            "result_status_code": 6,
                        },
                    )
                    try:
                        if sport == "football":
                            result = FootballResult(
                                fixture, home_score, away_score, "finished", reference
                            )
                        else:
                            result = BasketballResult(
                                fixture, home_score, away_score, "finished", reference
                            )
                    except DataValidationError:
                        stats["invalid_score_events"] += 1
                        continue
                    results.append(result)
                    emitted.add(event_key)
                    stats["matched_event_ids"] += 1
                    stats["accepted_finished_results"] += 1

        if stats["result_request_errors"]:
            stats["status"] = "PARTIAL" if results else "FAILED"
        elif stats["linked_predictions_outside_provider_history"]:
            stats["status"] = "PARTIAL_HISTORY_WINDOW" if results else "HISTORY_WINDOW_LIMITED"
        elif not results:
            stats["status"] = "NO_VERIFIED_FINISHED_RESULTS"
        return results, stats
