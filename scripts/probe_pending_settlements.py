"""Audit unresolved past V8 predictions and append only provider-verified settlements."""
from __future__ import annotations
import argparse, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.engine.config import (IDDAA_EVENT_LINKS_FILE, MODEL_STATE_FILE, PERFORMANCE_HISTORY_FILE, PREDICTIONS_FILE, SETTLEMENTS_FILE)
from scripts.engine.data.basketball import BasketballDataService
from scripts.engine.data.football import FootballDataService
from scripts.engine.data.iddaa_com import IddaaComClient
from scripts.engine.data.iddaa_results import IddaaComResultsProvider
from scripts.engine.learning.engine import LearningEngine
from scripts.engine.storage.predictions import PredictionStore
from scripts.engine.storage.settlements import SettlementStore, _bounded_detail_candidates, _detail_fixture, _detail_result, _prediction_matches_fixture
from scripts.engine.storage.iddaa_event_links import IddaaEventLinkStore


def _status(payload: Any) -> str | None:
    raw = payload.get("match") if isinstance(payload, Mapping) else None
    if not isinstance(raw, Mapping) and isinstance(payload, Mapping):
        data = payload.get("data")
        raw = data.get("match") if isinstance(data, Mapping) else None
    value = (raw.get("status") or raw.get("match_status") or raw.get("matchStatus")) if isinstance(raw, Mapping) else None
    if isinstance(value, Mapping):
        value = value.get("name") or value.get("short") or value.get("type")
    return str(value) if value is not None else None


def probe_pending_results(predictions, settlements, client, *, now=None, settlement_store=None, apply=False, max_detail_lookups=8):
    reference = now or datetime.now(timezone.utc)
    if reference.tzinfo is None or reference.utcoffset() is None:
        raise ValueError("now timezone-aware olmalıdır.")
    reference = reference.astimezone(timezone.utc)
    if apply and settlement_store is None:
        raise ValueError("apply=True için settlement_store gereklidir")
    if isinstance(max_detail_lookups, bool) or not isinstance(max_detail_lookups, int) or max_detail_lookups < 0:
        raise ValueError("max_detail_lookups negatif olmayan tam sayı olmalıdır")
    settled_count = 0
    settled = {r.get("prediction_id") for r in settlements if isinstance(r, Mapping)}
    pending = []
    for row in predictions:
        if not isinstance(row, Mapping) or row.get("prediction_id") in settled or row.get("sport") not in {"football", "basketball"}:
            continue
        try:
            kickoff = datetime.fromisoformat(str(row.get("kickoff", "")).replace("Z", "+00:00"))
        except ValueError:
            continue
        if kickoff.tzinfo is not None and kickoff.utcoffset() is not None and kickoff.astimezone(timezone.utc) <= reference:
            pending.append(dict(row))

    cache, output = {}, []
    rotation = reference.toordinal() * 4 + reference.hour // 6
    detail_candidates = _bounded_detail_candidates(pending, max_detail_lookups, rotation)
    selected_ids = {row.get("prediction_id") for row in detail_candidates}
    deferred_count = 0
    for row in pending:
        sport, meta = row["sport"], row.get("provider_event")
        meta = meta if isinstance(meta, Mapping) else {}
        slug, provider_id = meta.get("lookup_slug"), row.get("provider_match_id")
        lookups = []
        if sport == "basketball" and isinstance(slug, str) and slug.strip():
            lookups.append(("slug", slug.strip()))
        if isinstance(provider_id, (str, int)) and not isinstance(provider_id, bool) and str(provider_id).strip():
            lookups.append(("id", str(provider_id).strip()))
        if sport != "basketball" and isinstance(slug, str) and slug.strip():
            lookups.append(("slug", slug.strip()))

        item = {"prediction_id": str(row.get("prediction_id", ""))[:12],
                "sport": sport, "kickoff": row.get("kickoff"),
                "home": row.get("home_name"), "away": row.get("away_name"),
                "status": "NO_LOOKUP_CANDIDATE", "provider_status": None,
                "score": None, "lookup_attempts": 0}
        if row.get("prediction_id") not in selected_ids:
            item["status"] = "DEFERRED_LOOKUP_BUDGET"
            deferred_count += 1
            output.append(item)
            continue
        for mode, candidate in lookups:
            key = (sport, mode, candidate)
            try:
                if key not in cache:
                    kwargs = {"sport": sport, "max_retries": 1, "timeout": 10}
                    kwargs["match_id" if mode == "id" else "slug"] = candidate
                    cache[key] = client.get_match_details(**kwargs)
                payload = cache[key]
                item["lookup_attempts"] += 1
                item["provider_status"] = _status(payload)
                raw_detail = payload.get("match") if isinstance(payload, Mapping) else None
                if isinstance(raw_detail, Mapping):
                    item["provider_status_text"] = raw_detail.get("status_text")
                    item["provider_time"] = raw_detail.get("time")
                    item["provider_home"] = raw_detail.get("home")
                    item["provider_away"] = raw_detail.get("away")
                    item["provider_competition"] = raw_detail.get("competition")
                    item["provider_scores"] = {
                        "home": raw_detail.get("home_score"),
                        "away": raw_detail.get("away_score"),
                    }
            except Exception as exc:
                item["lookup_attempts"] += 1
                item["status"] = "REQUEST_FAILED"
                item["error_type"] = type(exc).__name__
                continue
            service = FootballDataService if sport == "football" else BasketballDataService
            result = _detail_result(service, payload)
            if result is None:
                detail_fixture = _detail_fixture(service, payload)
                if detail_fixture is not None and not _prediction_matches_fixture(row, detail_fixture):
                    item["status"] = "EVENT_IDENTITY_MISMATCH"
                else:
                    item["status"] = "NOT_FINISHED_OR_INVALID_DETAIL"
                continue
            if not _prediction_matches_fixture(row, result.fixture):
                item["status"] = "EVENT_IDENTITY_MISMATCH"
                continue
            item["status"] = "VERIFIED_FINISHED"
            item["score"] = {"home": result.home_score, "away": result.away_score}
            item["result_provider_match_id"] = result.fixture.provider_match_id
            if apply:
                try:
                    rows = settlement_store.settle(result, settled_at=reference)
                    item["settled"] = bool(rows)
                    settled_count += len(rows)
                except Exception as exc:
                    item["settled"] = False
                    item["settlement_error_type"] = type(exc).__name__
                    item["status"] = "SETTLEMENT_WRITE_FAILED"
            break
        output.append(item)

    by_sport = {}
    for sport in ("football", "basketball"):
        rows = [r for r in output if r["sport"] == sport]
        status_counts = {}
        status_text_counts = {}
        for item in rows:
            provider_status = item.get("provider_status")
            provider_status_text = item.get("provider_status_text")
            if isinstance(provider_status, str) and provider_status.strip():
                key = provider_status.strip()
                status_counts[key] = status_counts.get(key, 0) + 1
            if isinstance(provider_status_text, str) and provider_status_text.strip():
                key = provider_status_text.strip()
                status_text_counts[key] = status_text_counts.get(key, 0) + 1
        by_sport[sport] = {
            "pending_checked": len(rows),
            "verified_finished": sum(r["status"] == "VERIFIED_FINISHED" for r in rows),
            "not_finished_or_invalid": sum(r["status"] == "NOT_FINISHED_OR_INVALID_DETAIL" for r in rows),
            "identity_mismatch": sum(r["status"] == "EVENT_IDENTITY_MISMATCH" for r in rows),
            "request_failed": sum(r["status"] == "REQUEST_FAILED" for r in rows),
            "no_lookup_candidate": sum(r["status"] == "NO_LOOKUP_CANDIDATE" for r in rows),
            "deferred_by_lookup_budget": sum(r["status"] == "DEFERRED_LOOKUP_BUDGET" for r in rows),
            "provider_status_counts": status_counts,
            "provider_status_text_counts": status_text_counts,
        }
    verified = [r for r in output if r["status"] == "VERIFIED_FINISHED"]
    return {"status": "SUCCEEDED", "read_only": not apply, "generated_at": reference.isoformat(),
            "pending_checked": len(output), "verified_finished": len(verified), "settled_count": settled_count, "apply_mode": bool(apply),
            "detail_lookup_budget": max_detail_lookups, "deferred_by_lookup_budget": deferred_count,
            "by_sport": by_sport, "verified_samples": verified[:100],
            "unresolved_samples": [r for r in output if r["status"] != "VERIFIED_FINISHED"][:100]}



def _is_past_kickoff(raw_value: Any, reference: datetime) -> bool:
    try:
        kickoff = datetime.fromisoformat(str(raw_value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return False
    return (
        kickoff.tzinfo is not None
        and kickoff.utcoffset() is not None
        and kickoff.astimezone(timezone.utc) <= reference.astimezone(timezone.utc)
    )


def reconcile_pending_results_from_feed(
    predictions, settlement_store, client, *, now=None, iddaa_results_client=None,
    event_id_links=None, event_link_ledger_diagnostics=None,
):
    """Use SportScore finished feeds first, then strict ID/slug detail fallback."""
    reference = now or datetime.now(timezone.utc)
    if reference.tzinfo is None or reference.utcoffset() is None:
        raise ValueError("now timezone-aware olmalıdır.")
    reference = reference.astimezone(timezone.utc)
    settlements = settlement_store.list_records()
    settled_ids = {
        row.get("prediction_id") for row in settlements if isinstance(row, Mapping)
    }
    pending_dates = []
    for row in predictions:
        if not isinstance(row, Mapping) or row.get("prediction_id") in settled_ids:
            continue
        if row.get("sport") not in {"football", "basketball"}:
            continue
        try:
            kickoff = datetime.fromisoformat(str(row.get("kickoff", "")).replace("Z", "+00:00"))
        except (TypeError, ValueError):
            continue
        if kickoff.tzinfo is not None and kickoff.utcoffset() is not None:
            kickoff = kickoff.astimezone(timezone.utc)
            if kickoff <= reference:
                pending_dates.append(kickoff.date())
    if not pending_dates:
        return {
            "status": "SUCCEEDED", "read_only": False,
            "generated_at": reference.isoformat(), "pending_checked": 0,
            "verified_finished": 0, "settled_count": 0, "apply_mode": True,
            "by_sport": {}, "errors": [], "unresolved_samples": [],
        }

    start_date = min(pending_dates)
    end_date = reference.date()
    feed_window_truncated = False
    earliest_allowed = end_date - timedelta(days=90)
    if start_date < earliest_allowed:
        start_date = earliest_allowed
        feed_window_truncated = True

    created = settlement_store.reconcile_provider(
        client, start_date.isoformat(), end_date.isoformat(), settled_at=reference
    )
    stats = settlement_store.last_reconciliation_stats
    errors = list(settlement_store.last_reconciliation_errors)
    by_sport = stats.get("by_sport", {})
    pending_checked = sum(
        int(row.get("pending_past_kickoff_predictions", 0) or 0)
        for row in by_sport.values() if isinstance(row, Mapping)
    )
    verified_finished = int(stats.get("accepted_finished_results", 0) or 0)
    secondary_providers: dict[str, Any] = {}
    if iddaa_results_client is not None:
        try:
            # SportScore is reconciled first. Refresh append-only IDs so the
            # official iddaa results feed never re-processes rows settled above.
            current_settled_ids = {
                row.get("prediction_id")
                for row in settlement_store.list_records()
                if isinstance(row, Mapping)
                and isinstance(row.get("prediction_id"), str)
            }
            iddaa_results, iddaa_stats = IddaaComResultsProvider(
                iddaa_results_client,
                max_dates_per_sport=14,
                recent_dates_per_sport=7,
            ).fetch_for_predictions(
                predictions,
                start_date=start_date.isoformat(),
                end_date=end_date.isoformat(),
                now=reference,
                settled_prediction_ids=current_settled_ids,
                event_id_links=event_id_links,
            )
            iddaa_created = settlement_store.reconcile(
                iddaa_results, settled_at=reference
            )
            created.extend(iddaa_created)
            iddaa_stats["settled_predictions"] = len(iddaa_created)
            iddaa_stats["event_ids_from_append_only_ledger"] = (
                iddaa_stats.get("sidecar_linked_predictions", 0)
            )
            iddaa_stats["verified_finished_not_yet_settled"] = max(
                0,
                int(iddaa_stats.get("accepted_finished_results", 0) or 0)
                - len(iddaa_created),
            )
            secondary_providers["iddaa.com"] = iddaa_stats
            for provider_error in iddaa_stats.get("result_request_errors", []):
                errors.append(f"iddaa.com sonuç sorgusu: {str(provider_error)[:220]}")
            if iddaa_stats.get("status") == "FAILED" and not iddaa_stats.get("result_request_errors"):
                errors.append("iddaa.com sonuç sağlayıcısı FAILED döndürdü.")
            verified_finished += int(
                iddaa_stats.get("accepted_finished_results", 0) or 0
            )
        except Exception as exc:
            secondary_providers["iddaa.com"] = {
                "status": "FAILED",
                "error_type": type(exc).__name__,
                "error": str(exc)[:240],
                "settled_predictions": 0,
            }
            errors.append(
                f"iddaa.com sonuç akışı: {type(exc).__name__}: {str(exc)[:180]}"
            )
    unresolved_samples = []
    for sport, sport_stats in by_sport.items():
        if not isinstance(sport_stats, Mapping):
            continue
        for sample in sport_stats.get("pending_prediction_samples", []):
            if isinstance(sample, Mapping):
                unresolved_samples.append({"sport": sport, **dict(sample)})
    return {
        "status": "SUCCEEDED" if not errors else "SUCCEEDED_WITH_WARNINGS",
        "read_only": False, "generated_at": reference.isoformat(),
        "pending_checked": pending_checked,
        "verified_finished": verified_finished,
        "settled_count": len(created), "apply_mode": True,
        "feed_window": {"start": start_date.isoformat(), "end": end_date.isoformat(),
                        "truncated_to_90_days": feed_window_truncated},
        "by_sport": by_sport, "reconciliation_stats": stats,
        "secondary_providers": secondary_providers,
        "event_link_ledger": dict(event_link_ledger_diagnostics or {}),
        "errors": errors, "unresolved_samples": unresolved_samples[:20],
    }

def main():
    parser = argparse.ArgumentParser(description="Read-only or append verified V8 settlements.")
    parser.add_argument("--apply", action="store_true", help="Append only provider-verified finished results.")
    args = parser.parse_args()
    predictions = PredictionStore(PREDICTIONS_FILE).list_records()
    settlement_store = SettlementStore(PREDICTIONS_FILE, SETTLEMENTS_FILE)
    settlements = settlement_store.list_records()
    from scripts.sportscore_client import SportScoreClient
    client = SportScoreClient(timeout=15, max_retries=1, min_request_interval=1.25)
    iddaa_client = IddaaComClient(timeout=15, max_retries=1) if args.apply else None
    try:
        if args.apply:
            event_id_links: dict[str, str] = {}
            event_link_diagnostics: dict[str, Any] = {}
            try:
                event_id_links = IddaaEventLinkStore(
                    IDDAA_EVENT_LINKS_FILE
                ).mapping_for(predictions)
                event_link_diagnostics = {
                    "status": "SUCCEEDED",
                    "verified_links_available": len(event_id_links),
                }
            except Exception as exc:
                event_link_diagnostics = {
                    "status": "FAILED",
                    "error_type": type(exc).__name__,
                    "error": str(exc)[:200],
                }
            report = reconcile_pending_results_from_feed(
                predictions, settlement_store, client,
                iddaa_results_client=iddaa_client,
                event_id_links=event_id_links,
                event_link_ledger_diagnostics=event_link_diagnostics,
            )
            if event_link_diagnostics.get("status") == "FAILED":
                report.setdefault("errors", []).append(
                    "iddaa event link ledger unavailable: "
                    + str(event_link_diagnostics.get("error", "unknown error"))
                )
                report["status"] = "SUCCEEDED_WITH_WARNINGS"
            # Use the reconciliation counters directly; a second detail scan
            # duplicates provider traffic and cannot change settlement evidence.
            by_sport = report.get("by_sport", {})
            now_utc = datetime.now(timezone.utc)
            resolved_ids = {
                row.get("prediction_id")
                for row in settlement_store.list_records()
                if isinstance(row, Mapping)
                and isinstance(row.get("prediction_id"), str)
            }
            remaining_by_sport = {"football": 0, "basketball": 0}
            for row in predictions:
                if (
                    isinstance(row, Mapping)
                    and row.get("sport") in remaining_by_sport
                    and row.get("prediction_id") not in resolved_ids
                    and _is_past_kickoff(row.get("kickoff"), now_utc)
                ):
                    remaining_by_sport[row["sport"]] += 1
            report["remaining_pending_by_sport"] = remaining_by_sport
            report["remaining_pending_after_apply"] = sum(remaining_by_sport.values())
            report["verified_finished_not_yet_settled"] = sum(
                int(item.get("matched_but_not_settled", 0) or 0)
                for item in by_sport.values() if isinstance(item, Mapping)
            ) + sum(
                int(item.get("verified_finished_not_yet_settled", 0) or 0)
                for item in (report.get("secondary_providers") or {}).values()
                if isinstance(item, Mapping)
            )
            try:
                learning = LearningEngine(
                    PREDICTIONS_FILE,
                    SETTLEMENTS_FILE,
                    PERFORMANCE_HISTORY_FILE,
                    MODEL_STATE_FILE,
                )
                report["performance_checkpoint"] = learning.append_evaluation(
                    only_new_batch=True
                )
            except Exception as exc:
                report["performance_checkpoint"] = {
                    "checkpoint_status": "FAILED",
                    "error_type": type(exc).__name__,
                    "message": str(exc)[:240],
                }
                report["status"] = "SUCCEEDED_WITH_WARNINGS"
        else:
            report = probe_pending_results(predictions, settlements, client)
        print("V8_PENDING_SETTLEMENT_PROBE " + json.dumps(report, ensure_ascii=False, sort_keys=True))
    finally:
        client.close()
        if iddaa_client is not None:
            iddaa_client.close()


if __name__ == "__main__":
    main()
