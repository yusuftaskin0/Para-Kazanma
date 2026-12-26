"""Append-only, exact-identity links from V8 predictions to official iddaa event IDs."""
from __future__ import annotations

import fcntl
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping


_EVENT_ID = re.compile(r"^[A-Za-z0-9_-]{1,80}$")


def _normalized_text(value: Any) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    return " ".join(value.casefold().split())


def _aware_utc(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError:
            return None
    else:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _event_id(value: Any) -> str | None:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        return None
    candidate = str(value).strip()
    return candidate if _EVENT_ID.fullmatch(candidate) else None


def _row_identity(row: Mapping[str, Any]) -> tuple[str, ...] | None:
    sport = _normalized_text(row.get("sport"))
    provider = _normalized_text(row.get("provider"))
    provider_match_id = row.get("provider_match_id")
    fixture_identity = row.get("fixture_identity")
    home = _normalized_text(row.get("home_name"))
    away = _normalized_text(row.get("away_name"))
    competition = _normalized_text(row.get("competition"))
    kickoff = _aware_utc(row.get("kickoff"))
    if (
        sport not in {"football", "basketball"}
        or provider is None
        or not isinstance(provider_match_id, str)
        or not provider_match_id.strip()
        or not isinstance(fixture_identity, str)
        or not fixture_identity.strip()
        or home is None or away is None or competition is None or kickoff is None
    ):
        return None
    return (
        sport, provider, provider_match_id.strip(), fixture_identity.strip(),
        home, away, competition, kickoff.isoformat(),
    )


class IddaaEventLinkStore:
    """Persist exact event IDs separately; never rewrite immutable predictions."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def _read_unlocked(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        if self.path.stat().st_size > 64_000_000:
            raise ValueError("iddaa event-link ledger exceeds the 64 MB safety limit.")
        rows: list[dict[str, Any]] = []
        with self.path.open("r", encoding="utf-8") as handle:
            for number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid iddaa event-link JSONL at line {number}.") from exc
                if not isinstance(item, dict):
                    raise ValueError(f"Invalid iddaa event-link row at line {number}.")
                rows.append(item)
        return rows

    def list_records(self) -> list[dict[str, Any]]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        with lock_path.open("a+", encoding="utf-8") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_SH)
            try:
                return self._read_unlocked()
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def append_for_predictions(
        self,
        predictions: list[dict[str, Any]],
        snapshot: Any,
        *,
        linked_at: datetime | None = None,
    ) -> dict[str, int]:
        """Link only predictions whose exact provider fixture key exists in the live snapshot."""
        if not isinstance(predictions, list) or any(not isinstance(row, dict) for row in predictions):
            raise ValueError("predictions must be a list of objects.")
        event_ids = getattr(snapshot, "fixture_iddaa_event_ids", None)
        if not isinstance(event_ids, Mapping) or not event_ids:
            return {
                "predictions_checked": len(predictions),
                "exact_links_appended": 0,
                "already_linked": 0,
                "conflicts_quarantined": 0,
                "missing_exact_fixture_links": len(predictions),
                "invalid_predictions_skipped": 0,
            }
        reference = linked_at or datetime.now(timezone.utc)
        if not isinstance(reference, datetime) or reference.tzinfo is None or reference.utcoffset() is None:
            raise ValueError("linked_at must be timezone-aware.")
        captured_at = reference.astimezone(timezone.utc).isoformat()

        candidates: list[dict[str, Any]] = []
        invalid = 0
        missing_link = 0
        for prediction in predictions:
            identity = _row_identity(prediction)
            prediction_id = prediction.get("prediction_id")
            if identity is None or not isinstance(prediction_id, str) or not prediction_id.strip():
                invalid += 1
                continue
            sport, provider, provider_match_id, fixture_identity, home, away, competition, kickoff = identity
            key = (sport, provider, provider_match_id)
            event_id = _event_id(event_ids.get(key))
            if event_id is None:
                missing_link += 1
                continue
            metadata = prediction.get("provider_event")
            existing_event_id = (
                _event_id(metadata.get("iddaa_event_id"))
                if isinstance(metadata, Mapping) else None
            )
            if existing_event_id is not None and existing_event_id != event_id:
                invalid += 1
                continue
            fixture_mbs = getattr(snapshot, "fixture_mbs", None)
            raw_mbs = fixture_mbs.get(key) if isinstance(fixture_mbs, Mapping) else None
            mbs = raw_mbs if isinstance(raw_mbs, int) and not isinstance(raw_mbs, bool) and raw_mbs in {1, 2} else None
            candidates.append({
                "schema_version": 1,
                "prediction_id": prediction_id.strip(),
                "fixture_identity": fixture_identity,
                "sport": sport,
                "provider": provider,
                "provider_match_id": provider_match_id,
                "home_name": prediction["home_name"],
                "away_name": prediction["away_name"],
                "competition": prediction["competition"],
                "kickoff": kickoff,
                "iddaa_event_id": event_id,
                "mbs": mbs,
                "source": "iddaa.com:sportsbookv2-exact-identity",
                "linked_at": captured_at,
            })

        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        appended = already = conflicts = 0
        with lock_path.open("a+", encoding="utf-8") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                existing_rows = self._read_unlocked()
                by_prediction: dict[str, list[dict[str, Any]]] = {}
                for row in existing_rows:
                    prediction_id = row.get("prediction_id")
                    if isinstance(prediction_id, str):
                        by_prediction.setdefault(prediction_id, []).append(row)
                new_lines: list[str] = []
                for candidate in candidates:
                    prior = by_prediction.get(candidate["prediction_id"], [])
                    if prior:
                        same = all(
                            row.get("iddaa_event_id") == candidate["iddaa_event_id"]
                            and row.get("fixture_identity") == candidate["fixture_identity"]
                            and row.get("provider_match_id") == candidate["provider_match_id"]
                            and row.get("sport") == candidate["sport"]
                            and _row_identity(row) == _row_identity(candidate)
                            for row in prior
                        )
                        if same:
                            already += 1
                        else:
                            conflicts += 1
                        continue
                    new_lines.append(
                        json.dumps(candidate, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))
                        + "\n"
                    )
                    by_prediction[candidate["prediction_id"]] = [candidate]
                if new_lines:
                    fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
                    with os.fdopen(fd, "a", encoding="utf-8") as output:
                        output.writelines(new_lines)
                        output.flush()
                        os.fsync(output.fileno())
                    appended = len(new_lines)
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        return {
            "predictions_checked": len(predictions),
            "exact_links_appended": appended,
            "already_linked": already,
            "conflicts_quarantined": conflicts,
            "missing_exact_fixture_links": missing_link,
            "invalid_predictions_skipped": invalid,
        }

    def mapping_for(self, predictions: list[dict[str, Any]]) -> dict[str, str]:
        """Return only non-conflicting links whose entire saved fixture identity still matches."""
        if not isinstance(predictions, list):
            raise ValueError("predictions must be a list.")
        rows = self.list_records()
        grouped: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            prediction_id = row.get("prediction_id")
            if isinstance(prediction_id, str):
                grouped.setdefault(prediction_id, []).append(row)

        output: dict[str, str] = {}
        for prediction in predictions:
            if not isinstance(prediction, dict):
                continue
            prediction_id = prediction.get("prediction_id")
            if not isinstance(prediction_id, str):
                continue
            links = grouped.get(prediction_id, [])
            if not links:
                continue
            valid_event_ids = {
                _event_id(link.get("iddaa_event_id"))
                for link in links
            }
            if len(valid_event_ids) != 1 or None in valid_event_ids:
                continue
            current_identity = _row_identity(prediction)
            if current_identity is None:
                continue
            if any(_row_identity(link) != current_identity for link in links):
                continue
            metadata = prediction.get("provider_event")
            inline_id = (
                _event_id(metadata.get("iddaa_event_id"))
                if isinstance(metadata, Mapping) else None
            )
            linked_id = next(iter(valid_event_ids))
            if inline_id is not None and inline_id != linked_id:
                continue
            output[prediction_id] = linked_id
        return output
