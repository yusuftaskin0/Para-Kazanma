"""Auditable learning workflow with holdout-gated parameter deployment."""
from __future__ import annotations

import fcntl
import hashlib
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from ..errors import DataValidationError, PersistenceError
from .calibration import fit_market_calibrators
from .metrics import calculate_metrics, grouped_metrics


def _match_result_scorecards(observations: list[dict[str, Any]]) -> dict[str, Any]:
    """Score one canonical match outcome per settled prediction, separate from market rows."""
    required_markets = {
        "football": ("home_win", "draw", "away_win"),
        "basketball": ("home_win", "away_win"),
    }
    by_prediction: dict[str, dict[str, Any]] = {}
    for row in observations:
        if not isinstance(row, Mapping):
            continue
        sport = row.get("sport")
        markets = required_markets.get(sport)
        prediction_id = row.get("prediction_id")
        market = row.get("market")
        if not markets or not isinstance(prediction_id, str) or market not in markets:
            continue
        bucket = by_prediction.setdefault(prediction_id, {"sport": sport, "markets": {}})
        if bucket["sport"] != sport:
            bucket["invalid"] = True
            continue
        if market in bucket["markets"]:
            bucket["invalid"] = True
            continue
        bucket["markets"][market] = row

    scored: dict[str, list[dict[str, float | bool]]] = {
        sport: [] for sport in required_markets
    }
    for bucket in by_prediction.values():
        if bucket.get("invalid"):
            continue
        sport = bucket["sport"]
        market_names = required_markets[sport]
        rows = bucket["markets"]
        if any(market not in rows for market in market_names):
            continue
        probabilities: dict[str, float] = {}
        actual: dict[str, bool] = {}
        valid = True
        for market in market_names:
            row = rows[market]
            raw_probability = row.get("probability")
            raw_outcome = row.get("outcome")
            if (
                isinstance(raw_probability, bool)
                or not isinstance(raw_probability, (int, float))
                or not math.isfinite(float(raw_probability))
                or not 0.0 <= float(raw_probability) <= 1.0
                or raw_outcome not in (True, False, 0, 1)
            ):
                valid = False
                break
            probabilities[market] = float(raw_probability)
            actual[market] = bool(raw_outcome)
        if not valid or sum(actual.values()) != 1:
            continue
        probability_total = sum(probabilities.values())
        if not math.isclose(probability_total, 1.0, rel_tol=0.0, abs_tol=0.02):
            continue
        predicted_market = max(market_names, key=lambda market: probabilities[market])
        actual_market = next(market for market in market_names if actual[market])
        top_probability = probabilities[predicted_market]
        scored[sport].append({
            "confidence": top_probability,
            "correct": predicted_market == actual_market,
            "brier": sum(
                (probabilities[market] - (1.0 if actual[market] else 0.0)) ** 2
                for market in market_names
            ),
            "log_loss": -math.log(max(1e-15, probabilities[actual_market])),
        })

    def summarize(rows: list[dict[str, float | bool]]) -> dict[str, Any]:
        count = len(rows)
        if not count:
            return {
                "unique_match_count": 0,
                "accuracy": None,
                "mean_top_probability": None,
                "multiclass_brier": None,
                "log_loss": None,
            }
        return {
            "unique_match_count": count,
            "accuracy": sum(bool(row["correct"]) for row in rows) / count,
            "mean_top_probability": sum(float(row["confidence"]) for row in rows) / count,
            "multiclass_brier": sum(float(row["brier"]) for row in rows) / count,
            "log_loss": sum(float(row["log_loss"]) for row in rows) / count,
        }

    by_sport: dict[str, Any] = {}
    edges = (0.0, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
    for sport, rows in scored.items():
        if not rows:
            continue
        summary = summarize(rows)
        summary["at_least_70_percent"] = summarize(
            [row for row in rows if float(row["confidence"]) >= 0.70]
        )
        bands = []
        for index, (lower, upper) in enumerate(zip(edges, edges[1:])):
            members = [
                row for row in rows
                if lower <= float(row["confidence"]) < upper
                or (index == len(edges) - 2 and float(row["confidence"]) == 1.0)
            ]
            item = summarize(members)
            item.update({"lower": lower, "upper": upper})
            bands.append(item)
        summary["confidence_bands"] = bands
        by_sport[sport] = summary

    return {
        "by_sport": by_sport,
        "definition": (
            "Tek bir kanonik sonuçlandırılmış fikstür için yalnızca maç sonucu pazarları "
            "kullanılır. Doğruluk argmax kazanan yönünü, Brier çok sınıflı kare hatayı, "
            "log-loss gerçekleşen sonucun negatif log olasılığını ölçer. Farklı sporlar "
            "ayrı raporlanır; bu ölçüm bahis ROI'si değildir."
        ),
    }


class LearningEngine:
    """Measures settled predictions and deploys only externally validated params.

    This component never edits Python source. Candidate parameters must be
    explicitly supplied and satisfy configured numeric bounds. A caller must
    provide baseline/candidate holdout log-loss measurements before promotion.
    """

    def __init__(self, predictions_path: str | Path, settlements_path: str | Path,
                 history_path: str | Path, state_path: str | Path,
                 *, batch_size: int = 10, minimum_holdout: int = 30,
                 minimum_improvement: float = 0.005,
                 parameter_bounds: Mapping[str, tuple[float, float]] | None = None,
                 recommendations_path: str | Path | None = None):
        if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size < 1:
            raise DataValidationError("batch_size pozitif tam sayı olmalıdır.")
        if isinstance(minimum_holdout, bool) or not isinstance(minimum_holdout, int) or minimum_holdout < 1:
            raise DataValidationError("minimum_holdout pozitif tam sayı olmalıdır.")
        if not math.isfinite(minimum_improvement) or minimum_improvement < 0:
            raise DataValidationError("minimum_improvement negatif olmayan sonlu sayı olmalıdır.")
        self.predictions_path = Path(predictions_path)
        self.settlements_path = Path(settlements_path)
        self.history_path = Path(history_path)
        self.state_path = Path(state_path)
        self.recommendations_path = Path(recommendations_path) if recommendations_path is not None else self.predictions_path.parent / "recommendations.jsonl"
        self.batch_size = batch_size
        self.minimum_holdout = minimum_holdout
        self.minimum_improvement = float(minimum_improvement)
        self.last_deduplication_stats: dict[str, int] = {
            "duplicate_event_groups": 0,
            "duplicate_prediction_records": 0,
            "duplicate_settlements_ignored": 0,
        }
        self.parameter_bounds = dict(parameter_bounds or {
            "football_home_advantage": (0.80, 1.30),
            "basketball_home_advantage": (0.0, 8.0),
            "football_goal_rate_scale": (0.70, 1.30),
            "basketball_score_scale": (0.80, 1.20),
        })

    @staticmethod
    def _read_jsonl(path: Path, label: str) -> list[dict[str, Any]]:
        if not path.exists():
            return []
        rows = []
        try:
            with path.open("r", encoding="utf-8") as handle:
                for line_no, line in enumerate(handle, 1):
                    if not line.strip():
                        continue
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise PersistenceError(f"{label} JSONL bozuk; satır {line_no}.") from exc
                    if not isinstance(row, dict):
                        raise PersistenceError(f"{label} satır {line_no} nesne değil.")
                    rows.append(row)
        except OSError as exc:
            raise PersistenceError(f"{label} okunamadı.") from exc
        return rows

    def observations(self, *, for_calibration: bool = False) -> list[dict[str, Any]]:
        """Return settled market observations; calibration may request raw source probabilities."""
        if not isinstance(for_calibration, bool):
            raise DataValidationError("for_calibration boolean olmalıdır.")
        predictions = self._read_jsonl(self.predictions_path, "Tahminler")
        settlements = self._read_jsonl(self.settlements_path, "Sonuçlar")
        by_id = {row.get("prediction_id"): row for row in predictions}
        if len(by_id) != len(predictions):
            raise PersistenceError("Tahmin dosyasında yinelenen prediction_id var.")

        def event_key(row: dict[str, Any]) -> tuple[str, str, str, str, str, str, str]:
            normalize = lambda value: " ".join(str(value).casefold().split())
            kickoff = datetime.fromisoformat(row["kickoff"])
            if kickoff.tzinfo is None or kickoff.utcoffset() is None:
                raise ValueError("kickoff timezone missing")
            return (
                normalize(row.get("sport", "")),
                normalize(row.get("home_name", "")),
                normalize(row.get("away_name", "")),
                normalize(row.get("competition", "")),
                kickoff.astimezone(timezone.utc).isoformat(),
                str(row.get("profile", "default")),
                str(row.get("model_version", "")),
            )

        grouped: dict[tuple[str, str, str, str, str, str, str], list[dict[str, Any]]] = {}
        keys_by_id: dict[str, tuple[str, str, str, str, str, str, str]] = {}
        for prediction in predictions:
            prediction_id = prediction.get("prediction_id")
            try:
                key = event_key(prediction)
            except (KeyError, TypeError, ValueError):
                key = ("invalid", str(prediction_id), "", "", "", "", "")
            grouped.setdefault(key, []).append(prediction)
            if isinstance(prediction_id, str):
                keys_by_id[prediction_id] = key

        canonical_by_event = {
            key: min(
                rows,
                key=lambda row: (
                    str(row.get("recorded_at", "")),
                    str(row.get("prediction_id", "")),
                ),
            )
            for key, rows in grouped.items()
        }
        self.last_deduplication_stats = {
            "duplicate_event_groups": sum(1 for rows in grouped.values() if len(rows) > 1),
            "duplicate_prediction_records": sum(max(0, len(rows) - 1) for rows in grouped.values()),
            "duplicate_settlements_ignored": 0,
        }

        observations: list[dict[str, Any]] = []
        seen_prediction_ids: set[str] = set()
        seen_event_keys: set[tuple[str, str, str, str, str, str, str]] = set()
        for settlement in sorted(settlements, key=lambda row: str(row.get("settled_at", ""))):
            if settlement.get("status") != "SETTLED":
                continue
            prediction_id = settlement.get("prediction_id")
            if not isinstance(prediction_id, str):
                raise PersistenceError("Sonuç kaydında prediction_id geçersiz.")
            if prediction_id in seen_prediction_ids:
                raise PersistenceError("Bir tahmin birden fazla kez sonuçlandırılmış.")
            seen_prediction_ids.add(prediction_id)
            prediction = by_id.get(prediction_id)
            if prediction is None:
                raise PersistenceError("Sonuç kaydının eşleşen tahmini bulunamadı.")
            if (
                prediction.get("fixture_identity") != settlement.get("fixture_identity")
                or prediction.get("sport") != settlement.get("sport")
            ):
                raise PersistenceError("Tahmin ve sonuç kimlikleri uyuşmuyor.")

            key = keys_by_id[prediction_id]
            if key in seen_event_keys:
                self.last_deduplication_stats["duplicate_settlements_ignored"] += 1
                continue
            seen_event_keys.add(key)
            canonical = canonical_by_event[key]
            actual = settlement.get("actual_outcomes")
            if not isinstance(actual, dict):
                evaluated = settlement.get("evaluated_markets", {})
                actual = {
                    market: item.get("outcome")
                    for market, item in evaluated.items()
                    if isinstance(item, dict) and "outcome" in item
                } if isinstance(evaluated, dict) else {}
            probabilities = canonical.get("probabilities", {})
            if for_calibration:
                raw_probabilities = canonical.get("calibration_source_probabilities")
                if isinstance(raw_probabilities, dict):
                    probabilities = raw_probabilities
            if not isinstance(actual, dict) or not isinstance(probabilities, dict):
                raise PersistenceError("Sonuç veya tahmin pazar verisi geçersiz.")
            for market, probability in probabilities.items():
                if market in actual:
                    observations.append({
                        "prediction_id": canonical.get("prediction_id"),
                        "fixture_identity": canonical.get("fixture_identity"),
                        "recorded_at": canonical.get("recorded_at"),
                        "kickoff": canonical.get("kickoff"),
                        "sport": canonical.get("sport", "unknown"),
                        "competition": canonical.get("competition", "unknown"),
                        "market": market,
                        "model_version": canonical.get("model_version", "unknown"),
                        "probability": probability,
                        "outcome": actual[market],
                    })
        return observations

    @staticmethod
    def _recommendation_is_qualified(row: Mapping[str, Any]) -> bool:
        """Recheck every gate before a stored recommendation enters hit-rate metrics."""
        if row.get("status") != "RECOMMENDED" or row.get("gates_passed") is not True:
            return False
        try:
            captured = datetime.fromisoformat(str(row.get("odds_captured_at", "")).replace("Z", "+00:00"))
            recorded = datetime.fromisoformat(str(row.get("recorded_at", "")).replace("Z", "+00:00"))
            kickoff = datetime.fromisoformat(str(row.get("kickoff", "")).replace("Z", "+00:00"))
        except (TypeError, ValueError):
            return False
        if any(value.tzinfo is None or value.utcoffset() is None for value in (captured, recorded, kickoff)):
            return False
        captured, recorded, kickoff = (
            value.astimezone(timezone.utc) for value in (captured, recorded, kickoff)
        )
        probability = row.get("probability")
        decimal_odds = row.get("decimal_odds")
        expected_value = row.get("expected_value_per_unit")
        edge = row.get("edge")
        quality = row.get("data_quality")
        interval = row.get("bootstrap_interval_95")
        numeric = (probability, decimal_odds, expected_value, edge, quality,
                   row.get("monte_carlo_probability"), row.get("stress_test_probability"),
                   row.get("bootstrap_probability"))
        if any(
            isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(float(value))
            for value in numeric
        ):
            return False
        return bool(
            isinstance(row.get("fixture_identity"), str) and row.get("fixture_identity")
            and row.get("sport") in {"football", "basketball"}
            and isinstance(row.get("market"), str) and row.get("market")
            and isinstance(row.get("model_version"), str) and row.get("model_version")
            and isinstance(row.get("mbs"), int) and not isinstance(row.get("mbs"), bool) and row.get("mbs") == 1
            and row.get("odds_source") == "iddaa.com:sportsbookv2"
            and row.get("odds_parity_verified") is True
            and row.get("selected_quote_verified") is True
            and 0.70 <= float(probability) <= 1.0
            and 1.0 < float(decimal_odds) <= 10000.0
            and float(expected_value) > 0.0
            and float(quality) >= 75.0
            and all(float(value) >= 0.70 for value in numeric[5:])
            and isinstance(interval, (list, tuple)) and len(interval) == 2
            and all(
                isinstance(value, (int, float)) and not isinstance(value, bool)
                and math.isfinite(float(value)) for value in interval
            )
            and 0.70 <= float(interval[0]) <= float(interval[1]) <= 1.0
            and captured <= recorded <= kickoff
            and (recorded - captured).total_seconds() <= 900
        )

    def record_recommendations(
        self, candidates: list[dict[str, Any]] | None, *, recorded_at: datetime | str
    ) -> dict[str, int]:
        """Append one auditable recommendation per event/market/model, never duplicate it."""
        if candidates is None:
            candidates = []
        if not isinstance(candidates, list):
            raise DataValidationError("Bahis önerileri liste olmalıdır.")
        if isinstance(recorded_at, str):
            try:
                recorded = datetime.fromisoformat(recorded_at.replace("Z", "+00:00"))
            except ValueError as exc:
                raise DataValidationError("recorded_at geçerli ISO-8601 olmalıdır.") from exc
        else:
            recorded = recorded_at
        if not isinstance(recorded, datetime) or recorded.tzinfo is None or recorded.utcoffset() is None:
            raise DataValidationError("recorded_at timezone-aware olmalıdır.")
        recorded = recorded.astimezone(timezone.utc)

        self.recommendations_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.recommendations_path.with_suffix(self.recommendations_path.suffix + ".lock")
        appended = skipped = 0
        try:
            with lock_path.open("a+", encoding="utf-8") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    existing = self._read_jsonl(self.recommendations_path, "Bahis önerileri")
                    known = {
                        row.get("recommendation_id") for row in existing
                        if isinstance(row.get("recommendation_id"), str)
                    }
                    output_rows = []
                    for candidate in candidates:
                        if not isinstance(candidate, Mapping):
                            skipped += 1
                            continue
                        row = dict(candidate)
                        row["recorded_at"] = recorded.isoformat()
                        row["status"] = "RECOMMENDED"
                        row["gates_passed"] = True
                        identity_parts = (
                            str(row.get("fixture_identity", "")),
                            str(row.get("market", "")),
                            str(row.get("kickoff", "")),
                            str(row.get("model_version", "")),
                        )
                        recommendation_id = hashlib.sha256("|".join(identity_parts).encode("utf-8")).hexdigest()
                        row["recommendation_id"] = recommendation_id
                        if recommendation_id in known or not self._recommendation_is_qualified(row):
                            skipped += 1
                            continue
                        known.add(recommendation_id)
                        output_rows.append(json.dumps(
                            row, ensure_ascii=False, sort_keys=True,
                            allow_nan=False, separators=(",", ":")
                        ) + "\n")
                    if output_rows:
                        fd = os.open(
                            self.recommendations_path,
                            os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600
                        )
                        with os.fdopen(fd, "a", encoding="utf-8") as output:
                            output.writelines(output_rows)
                            output.flush()
                            os.fsync(output.fileno())
                        appended = len(output_rows)
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        except (OSError, TypeError, ValueError) as exc:
            raise PersistenceError("Nitelikli bahis önerileri kaydedilemedi.") from exc
        return {"appended": appended, "skipped": skipped}

    def recommendation_performance(self) -> dict[str, Any]:
        """Measure only persisted, fully gated recommendations after verified settlement."""
        recommendations = self._read_jsonl(self.recommendations_path, "Bahis önerileri")
        settlements = self._read_jsonl(self.settlements_path, "Sonuçlar")
        settlement_by_identity = {
            row.get("fixture_identity"): row
            for row in settlements
            if row.get("status") == "SETTLED" and isinstance(row.get("fixture_identity"), str)
        }
        seen_ids: set[str] = set()
        qualified = settled = wins = losses = 0
        net_units = 0.0
        odds_values: list[float] = []
        probabilities: list[float] = []
        expected_values: list[float] = []
        for row in recommendations:
            recommendation_id = row.get("recommendation_id")
            if not isinstance(recommendation_id, str) or recommendation_id in seen_ids:
                continue
            seen_ids.add(recommendation_id)
            if not self._recommendation_is_qualified(row):
                continue
            qualified += 1
            decimal_odds = float(row["decimal_odds"])
            odds_values.append(decimal_odds)
            probabilities.append(float(row["probability"]))
            expected_values.append(float(row["expected_value_per_unit"]))
            settlement = settlement_by_identity.get(row.get("fixture_identity"))
            actual = settlement.get("actual_outcomes") if isinstance(settlement, Mapping) else None
            market = row.get("market")
            if not isinstance(actual, Mapping) or market not in actual:
                continue
            outcome = actual[market]
            if outcome not in (True, False, 0, 1):
                continue
            settled += 1
            if bool(outcome):
                wins += 1
                net_units += decimal_odds - 1.0
            else:
                losses += 1
                net_units -= 1.0

        return {
            "definition": "Only persisted picks passing MBS=1, exact iddaa.com quote/parity, freshness <=15 minutes, data quality >=75, model/MC/stress/bootstrap probability >=70%, and bootstrap 95% lower bound >=70%. One unit flat stake; excludes commission.",
            "qualified_recommendations": qualified,
            "settled_qualified_recommendations": settled,
            "pending_qualified_recommendations": qualified - settled,
            "wins": wins,
            "losses": losses,
            "hit_rate": wins / settled if settled else None,
            "net_units": net_units if settled else None,
            "roi": net_units / settled if settled else None,
            "average_decimal_odds": sum(odds_values) / len(odds_values) if odds_values else None,
            "average_model_probability": sum(probabilities) / len(probabilities) if probabilities else None,
            "average_expected_value_per_unit": sum(expected_values) / len(expected_values) if expected_values else None,
            "note": "Gerçek bahis kazanma oranı yalnızca kaydedilmiş, tüm kapıları geçmiş öneriler sonuçlandığında hesaplanır. Genel pazar doğruluğu bu oranın yerine geçmez.",
        }

    def evaluate(self) -> dict[str, Any]:
        observations = self.observations()
        prediction_order = list(dict.fromkeys(row["prediction_id"] for row in observations))
        recent_ids = set(prediction_order[-self.batch_size:])
        recent_observations = [row for row in observations if row["prediction_id"] in recent_ids]
        milestones = []
        for target in (30, 50, 75, 100):
            ready = len(prediction_order) >= target
            selected_ids = set(prediction_order[:target]) if ready else set()
            selected_observations = [
                row for row in observations if row["prediction_id"] in selected_ids
            ]
            milestones.append({
                "target_predictions": target,
                "ready": ready,
                "settled_predictions": target if ready else len(prediction_order),
                "market_observations": len(selected_observations),
                "metrics": calculate_metrics(selected_observations) if ready else None,
            })
        return {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "settled_prediction_count": len(prediction_order),
            "market_observation_count": len(observations),
            "deduplication": dict(self.last_deduplication_stats),
            "overall": calculate_metrics(observations),
            "match_result_performance": _match_result_scorecards(observations),
            "by_sport_league_market": {
                key: metrics for key, metrics in grouped_metrics(observations).items()
                if int(metrics.get("count", 0) or 0) >= 5
            },
            "grouped_metric_retention": {
                "minimum_observations_per_group": 5,
                "total_groups": len(grouped_metrics(observations)),
                "stored_groups": sum(
                    int(metrics.get("count", 0) or 0) >= 5
                    for metrics in grouped_metrics(observations).values()
                ),
                "suppressed_low_sample_groups": sum(
                    int(metrics.get("count", 0) or 0) < 5
                    for metrics in grouped_metrics(observations).values()
                ),
                "note": "Beşten az pazar gözlemi bulunan lig/pazar grupları arşivde ayrıntılı kalibrasyon dilimleri olarak saklanmaz; toplam sayıları ayrıca raporlanır.",
            },
            "qualified_recommendation_performance": self.recommendation_performance(),
            "early_warning": {
                "batch_size": self.batch_size,
                "ready": len(recent_ids) >= self.batch_size,
                "prediction_count": len(recent_ids),
                "metrics": calculate_metrics(recent_observations),
                "note": "Son 10 sonuçlandırılmış tahmin erken uyarı penceresidir; tek başına model terfisi için yeterli değildir."
            },
            "settled_prediction_milestones": milestones,
            "milestone_note": "30/50/75/100 kontrol noktaları pazar satırlarını değil, benzersiz sonuçlandırılmış maç tahminlerini sayar.",
        }

    def append_evaluation(self, *, only_new_batch: bool = False) -> dict[str, Any]:
        """Persist a performance/calibration checkpoint after each new settled batch."""
        if not isinstance(only_new_batch, bool):
            raise DataValidationError("only_new_batch boolean olmalıdır.")
        report = self.evaluate()
        current_count = int(report.get("settled_prediction_count", 0) or 0)
        if only_new_batch:
            previous_count = 0
            previous_rows = self._read_jsonl(self.history_path, "Performans geçmişi")
            if previous_rows:
                try:
                    previous_count = int(previous_rows[-1].get("settled_prediction_count", 0) or 0)
                except (TypeError, ValueError):
                    previous_count = 0
            crossed_batch = (
                current_count >= self.batch_size
                and current_count // self.batch_size > previous_count // self.batch_size
            )
            if not crossed_batch:
                state = self._load_state()
                active = state.get("active_calibrators", {})
                report["checkpoint_status"] = "NO_NEW_SETTLED_BATCH"
                report["next_checkpoint_at"] = (current_count // self.batch_size + 1) * self.batch_size
                report["calibration"] = {
                    "active_calibrators": len(active) if isinstance(active, dict) else 0,
                    "promoted_this_checkpoint": 0,
                    "note": "Yeni 10 sonuçlandırılmış maçlık blok oluşmadı; kalibrasyon yeniden eğitilmedi.",
                }
                return report

        calibration_observations = self.observations(for_calibration=True)
        promoted, diagnostics = fit_market_calibrators(calibration_observations)
        state = self._load_state()
        active = state.get("active_calibrators", {})
        if not isinstance(active, dict):
            active = {}
        updated = 0
        updated_keys: list[str] = []
        now = datetime.now(timezone.utc).isoformat()
        for key, candidate in promoted.items():
            prior = active.get(key)
            prior_improvement = (
                float(prior.get("holdout_improvement", 0.0))
                if isinstance(prior, dict)
                and isinstance(prior.get("holdout_improvement", 0.0), (int, float))
                else 0.0
            )
            if prior is None or float(candidate["holdout_improvement"]) > prior_improvement:
                active[key] = {**candidate, "promoted_at": now}
                updated += 1
                updated_keys.append(key)
        state["active_calibrators"] = active
        state["last_calibration_evaluation_at"] = now
        if updated:
            self._write_state_atomic(state)

        report["checkpoint_status"] = "RECORDED"
        report["calibration"] = {
            "active_calibrators": len(active),
            "promoted_this_checkpoint": updated,
            "evaluated_markets": len(diagnostics),
            "insufficient_history": sum(row.get("status") == "INSUFFICIENT_HISTORY" for row in diagnostics),
            "no_validated_improvement": sum(row.get("status") == "NO_VALIDATED_IMPROVEMENT" for row in diagnostics),
            "promoted_markets": updated_keys,
            "minimum_train_events": 30,
            "minimum_holdout_events": 30,
            "minimum_holdout_log_loss_improvement": 0.005,
            "note": "Kalibratör yalnızca kronolojik holdout log-loss en az 0.005 iyileşirse etkinleşir; bahis ve simülasyon eşikleri değişmez.",
        }
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.history_path.with_suffix(self.history_path.suffix + ".lock")
        try:
            with lock_path.open("a+", encoding="utf-8") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    payload = json.dumps(
                        report, ensure_ascii=False, sort_keys=True,
                        allow_nan=False, separators=(",", ":")
                    ) + "\n"
                    fd = os.open(
                        self.history_path,
                        os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600
                    )
                    with os.fdopen(fd, "a", encoding="utf-8") as output:
                        output.write(payload)
                        output.flush()
                        os.fsync(output.fileno())
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        except (OSError, TypeError, ValueError) as exc:
            raise PersistenceError("Performans geçmişi yazılamadı.") from exc
        return report

    def _validate_parameters(self, params: Mapping[str, Any]) -> dict[str, float]:
        if not isinstance(params, Mapping) or not params:
            raise DataValidationError("Parametre adayı boş olamaz.")
        clean: dict[str, float] = {}
        for name, value in params.items():
            if name not in self.parameter_bounds:
                raise DataValidationError(f"İzin verilmeyen parametre: {name}")
            if isinstance(value, bool):
                raise DataValidationError(f"{name} boolean olamaz.")
            try:
                number = float(value)
            except (TypeError, ValueError, OverflowError) as exc:
                raise DataValidationError(f"{name} sayısal olmalıdır.") from exc
            low, high = self.parameter_bounds[name]
            if not math.isfinite(number) or not low <= number <= high:
                raise DataValidationError(f"{name} izin verilen [{low}, {high}] sınırları dışında.")
            clean[name] = number
        return clean

    def _load_state(self) -> dict[str, Any]:
        if not self.state_path.exists():
            return {"schema_version": 1, "active_version": "baseline-1", "active_parameters": {}, "versions": []}
        try:
            state = json.loads(self.state_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise PersistenceError("Model parametre durumu okunamadı.") from exc
        if not isinstance(state, dict) or not isinstance(state.get("versions"), list):
            raise PersistenceError("Model parametre durumu şeması geçersiz.")
        return state

    def promote_candidate(self, candidate_parameters: Mapping[str, Any], *,
                          baseline_holdout_log_loss: float,
                          candidate_holdout_log_loss: float,
                          holdout_prediction_count: int,
                          validation_note: str) -> dict[str, Any]:
        """Promote a bounded candidate only when holdout evidence is sufficient."""
        candidate = self._validate_parameters(candidate_parameters)
        if isinstance(holdout_prediction_count, bool) or not isinstance(holdout_prediction_count, int):
            raise DataValidationError("Holdout tahmin sayısı tam sayı olmalıdır.")
        if not isinstance(validation_note, str) or not validation_note.strip():
            raise DataValidationError("Doğrulama notu zorunludur.")
        scores = (baseline_holdout_log_loss, candidate_holdout_log_loss)
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0 for x in scores):
            raise DataValidationError("Holdout log-loss değerleri sonlu ve negatif olmayan sayılar olmalıdır.")

        state = self._load_state()
        baseline = float(baseline_holdout_log_loss)
        challenger = float(candidate_holdout_log_loss)
        improvement = baseline - challenger
        accepted = holdout_prediction_count >= self.minimum_holdout and improvement >= self.minimum_improvement
        now = datetime.now(timezone.utc).isoformat()
        previous = {"version": state.get("active_version", "baseline-1"),
                    "parameters": dict(state.get("active_parameters", {}))}
        version_number = len(state.get("versions", [])) + 1
        candidate_version = f"candidate-{version_number}"
        entry = {
            "candidate_version": candidate_version,
            "created_at": now, "candidate_parameters": candidate,
            "baseline_holdout_log_loss": baseline,
            "candidate_holdout_log_loss": challenger,
            "improvement": improvement,
            "holdout_prediction_count": holdout_prediction_count,
            "validation_note": validation_note.strip(),
            "decision": "PROMOTED" if accepted else "REJECTED",
            "previous_active": previous,
        }
        state.setdefault("versions", []).append(entry)
        if accepted:
            state["active_version"] = candidate_version
            state["active_parameters"] = candidate
            state["last_promotion_at"] = now
        state["last_candidate"] = entry
        self._write_state_atomic(state)
        return entry

    def rollback(self, *, reason: str) -> dict[str, Any]:
        if not isinstance(reason, str) or not reason.strip():
            raise DataValidationError("Rollback gerekçesi zorunludur.")
        state = self._load_state()
        versions = state.get("versions", [])
        rolled_back = {item.get("rolled_back_version") for item in state.get("rollback_history", [])}
        promoted = [v for v in versions
                    if v.get("decision") == "PROMOTED"
                    and v.get("candidate_version") not in rolled_back]
        if not promoted:
            raise DataValidationError("Geri alınabilecek yeni terfi edilmiş sürüm yok.")
        latest = promoted[-1]
        previous = latest.get("previous_active", {})
        state["active_version"] = previous.get("version", "baseline-1")
        state["active_parameters"] = previous.get("parameters", {})
        state["rollback_history"] = state.get("rollback_history", []) + [{
            "at": datetime.now(timezone.utc).isoformat(), "reason": reason.strip(),
            "rolled_back_version": latest.get("candidate_version"),
            "rolled_back_from": latest.get("candidate_parameters"),
            "active_version": state["active_version"],
        }]
        self._write_state_atomic(state)
        return state

    def _write_state_atomic(self, state: dict[str, Any]) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.state_path.with_suffix(self.state_path.suffix + ".lock")
        temp_path = self.state_path.with_suffix(self.state_path.suffix + ".tmp")
        try:
            with lock_path.open("a+", encoding="utf-8") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    payload = json.dumps(state, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2)
                    with temp_path.open("w", encoding="utf-8") as output:
                        output.write(payload)
                        output.flush()
                        os.fsync(output.fileno())
                    os.replace(temp_path, self.state_path)
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        except (OSError, TypeError, ValueError) as exc:
            raise PersistenceError("Model parametre durumu atomik kaydedilemedi.") from exc
