"""Auditable learning workflow with holdout-gated parameter deployment."""
from __future__ import annotations

import fcntl
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from ..errors import DataValidationError, PersistenceError
from .metrics import calculate_metrics, grouped_metrics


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
                 parameter_bounds: Mapping[str, tuple[float, float]] | None = None):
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

    def observations(self) -> list[dict[str, Any]]:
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
            if not isinstance(actual, dict) or not isinstance(probabilities, dict):
                raise PersistenceError("Sonuç veya tahmin pazar verisi geçersiz.")
            for market, probability in probabilities.items():
                if market in actual:
                    observations.append({
                        "prediction_id": canonical.get("prediction_id"),
                        "sport": canonical.get("sport", "unknown"),
                        "competition": canonical.get("competition", "unknown"),
                        "market": market,
                        "model_version": canonical.get("model_version", "unknown"),
                        "probability": probability,
                        "outcome": actual[market],
                    })
        return observations

    def recommendation_performance(self) -> dict[str, Any]:
        """Measure only fully gated, price-backed recommendations after verified settlement."""
        predictions = self._read_jsonl(self.predictions_path, "Tahminler")
        settlements = self._read_jsonl(self.settlements_path, "Sonuçlar")
        by_identity = {
            row.get("fixture_identity"): row
            for row in settlements
            if row.get("status") == "SETTLED" and isinstance(row.get("fixture_identity"), str)
        }
        status_counts: dict[str, int] = {}
        seen_events: set[tuple[str, str, str, str]] = set()
        qualified = settled = wins = losses = 0
        net_units = 0.0
        odds_values: list[float] = []
        probabilities: list[float] = []
        expected_values: list[float] = []

        for prediction in sorted(predictions, key=lambda row: str(row.get("recorded_at", ""))):
            assessment = prediction.get("bet_assessment")
            if not isinstance(assessment, Mapping):
                continue
            status = str(assessment.get("status", "UNKNOWN"))
            status_counts[status] = status_counts.get(status, 0) + 1
            if status != "VALUE_CANDIDATE_REVIEW" or assessment.get("probability_gate") != "PASS":
                continue
            fixture_identity = prediction.get("fixture_identity")
            market = assessment.get("market")
            probability = assessment.get("probability")
            decimal_odds = assessment.get("decimal_odds")
            expected_value = assessment.get("expected_value_per_unit")
            quality = prediction.get("data_quality")
            quality_score = quality.get("score") if isinstance(quality, Mapping) else None
            odds = prediction.get("odds")
            captured_raw = prediction.get("odds_captured_at")
            kickoff_raw = prediction.get("kickoff")
            recorded_raw = prediction.get("recorded_at")
            try:
                captured = datetime.fromisoformat(str(captured_raw).replace("Z", "+00:00"))
                kickoff = datetime.fromisoformat(str(kickoff_raw).replace("Z", "+00:00"))
                recorded = datetime.fromisoformat(str(recorded_raw).replace("Z", "+00:00"))
            except (TypeError, ValueError):
                continue
            if any(value.tzinfo is None or value.utcoffset() is None for value in (captured, kickoff, recorded)):
                continue
            captured, kickoff, recorded = (
                value.astimezone(timezone.utc) for value in (captured, kickoff, recorded)
            )
            if (
                not isinstance(fixture_identity, str) or not fixture_identity
                or not isinstance(market, str) or not market
                or not isinstance(probability, (int, float)) or isinstance(probability, bool)
                or not math.isfinite(float(probability)) or not 0.70 <= float(probability) <= 1.0
                or not isinstance(decimal_odds, (int, float)) or isinstance(decimal_odds, bool)
                or not math.isfinite(float(decimal_odds)) or not 1.0 < float(decimal_odds) <= 10000.0
                or not isinstance(expected_value, (int, float)) or isinstance(expected_value, bool)
                or not math.isfinite(float(expected_value)) or float(expected_value) <= 0
                or not isinstance(quality_score, (int, float)) or isinstance(quality_score, bool)
                or float(quality_score) < 80
                or quality.get("eligible") is not True
                or prediction.get("odds_parity_verified") is not True
                or prediction.get("odds_source") != "iddaa.com:sportsbookv2"
                or not isinstance(odds, Mapping)
                or market not in odds
                or not math.isclose(float(odds[market]), float(decimal_odds), rel_tol=0.0, abs_tol=1e-9)
                or captured > kickoff
                or abs((recorded - captured).total_seconds()) > 900
            ):
                continue

            simulations = prediction.get("simulations")
            if not isinstance(simulations, Mapping):
                continue
            mc = simulations.get("monte_carlo", {}).get("probabilities", {}) if isinstance(simulations.get("monte_carlo"), Mapping) else {}
            stress = simulations.get("stress_test", {}).get("probabilities", {}) if isinstance(simulations.get("stress_test"), Mapping) else {}
            bootstrap = simulations.get("bootstrap", {}).get("probabilities", {}) if isinstance(simulations.get("bootstrap"), Mapping) else {}
            intervals = simulations.get("bootstrap", {}).get("intervals_95", {}) if isinstance(simulations.get("bootstrap"), Mapping) else {}
            interval = intervals.get(market) if isinstance(intervals, Mapping) else None
            sim_values = [mc.get(market), stress.get(market), bootstrap.get(market)]
            if not all(
                isinstance(value, (int, float)) and not isinstance(value, bool)
                and math.isfinite(float(value)) and float(value) >= 0.70
                for value in sim_values
            ):
                continue
            if not (
                isinstance(interval, (list, tuple)) and len(interval) == 2
                and all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in interval)
                and 0.70 <= float(interval[0]) <= float(interval[1]) <= 1.0
            ):
                continue

            event_key = (
                str(prediction.get("sport", "")), fixture_identity,
                str(prediction.get("profile", "default")),
                str(prediction.get("model_version", "")),
            )
            if event_key in seen_events:
                continue
            seen_events.add(event_key)
            qualified += 1
            odds_values.append(float(decimal_odds))
            probabilities.append(float(probability))
            expected_values.append(float(expected_value))
            settlement = by_identity.get(fixture_identity)
            actual = settlement.get("actual_outcomes") if isinstance(settlement, Mapping) else None
            if not isinstance(actual, Mapping) or market not in actual:
                continue
            outcome = actual[market]
            if outcome not in (True, False, 0, 1):
                continue
            settled += 1
            if bool(outcome):
                wins += 1
                net_units += float(decimal_odds) - 1.0
            else:
                losses += 1
                net_units -= 1.0

        return {
            "definition": "Only persisted VALUE_CANDIDATE_REVIEW selections passing MBS=1, odds parity/freshness, data quality >=80, probability >=70%, positive EV, and MC/stress/bootstrap lower-bound gates. One unit flat stake; excludes commission.",
            "assessment_status_counts": status_counts,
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
            "note": "Yeterli sayıda sonuçlandırılmış ve tüm kapıları geçmiş kayıt yoksa kazanma oranı hesaplanmaz; genel pazar doğruluğu bahis kazanma oranı yerine kullanılamaz.",
        }

    def evaluate(self) -> dict[str, Any]:
        observations = self.observations()
        prediction_order = list(dict.fromkeys(row["prediction_id"] for row in observations))
        recent_ids = set(prediction_order[-self.batch_size:])
        recent_observations = [row for row in observations if row["prediction_id"] in recent_ids]
        return {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "settled_prediction_count": len(prediction_order),
            "market_observation_count": len(observations),
            "deduplication": dict(self.last_deduplication_stats),
            "overall": calculate_metrics(observations),
            "by_sport_league_market": grouped_metrics(observations),
            "qualified_recommendation_performance": self.recommendation_performance(),
            "early_warning": {
                "batch_size": self.batch_size,
                "ready": len(recent_ids) >= self.batch_size,
                "prediction_count": len(recent_ids),
                "metrics": calculate_metrics(recent_observations),
                "note": "Son 10 sonuçlandırılmış tahmin erken uyarı penceresidir; tek başına model terfisi için yeterli değildir."
            },
        }

    def append_evaluation(self) -> dict[str, Any]:
        report = self.evaluate()
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.history_path.with_suffix(self.history_path.suffix + ".lock")
        try:
            with lock_path.open("a+", encoding="utf-8") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    payload = json.dumps(report, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
                    fd = os.open(self.history_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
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
