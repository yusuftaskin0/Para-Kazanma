"""Chronological, holdout-gated probability calibration for V8 markets.

Calibration is deliberately conservative: each model/market needs at least
30 unique training fixtures and 30 later holdout fixtures. A temperature
parameter is promoted only when the untouched chronological holdout log-loss
improves by the configured minimum. This never changes data-quality, odds,
MBS, simulation, or minimum-probability gates.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping


EPSILON = 1e-12
DEFAULT_MIN_TRAIN_EVENTS = 30
DEFAULT_MIN_HOLDOUT_EVENTS = 30
DEFAULT_MIN_LOG_LOSS_IMPROVEMENT = 0.005


def _finite_probability(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    probability = float(value)
    if not math.isfinite(probability) or not 0.0 <= probability <= 1.0:
        return None
    return probability


def _logit(probability: float) -> float:
    clipped = min(1.0 - EPSILON, max(EPSILON, probability))
    return math.log(clipped / (1.0 - clipped))


def apply_temperature(probability: float, temperature: float) -> float:
    """Apply one-parameter logit temperature scaling to a binary probability."""
    p = _finite_probability(probability)
    if p is None:
        raise ValueError("Probability must be finite and in [0, 1].")
    if (
        isinstance(temperature, bool)
        or not isinstance(temperature, (int, float))
        or not math.isfinite(float(temperature))
        or not 0.25 <= float(temperature) <= 4.0
    ):
        raise ValueError("Temperature must be finite and in [0.25, 4.0].")
    z = _logit(p) / float(temperature)
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    exp_z = math.exp(z)
    return exp_z / (1.0 + exp_z)


def _binary_log_loss(rows: list[dict[str, Any]], temperature: float) -> float:
    total = 0.0
    for row in rows:
        probability = apply_temperature(float(row["probability"]), temperature)
        outcome = int(row["outcome"])
        clipped = min(1.0 - EPSILON, max(EPSILON, probability))
        total -= outcome * math.log(clipped) + (1 - outcome) * math.log(1.0 - clipped)
    return total / len(rows)


def fit_market_calibrators(
    observations: Iterable[Mapping[str, Any]],
    *,
    min_train_events: int = DEFAULT_MIN_TRAIN_EVENTS,
    min_holdout_events: int = DEFAULT_MIN_HOLDOUT_EVENTS,
    min_log_loss_improvement: float = DEFAULT_MIN_LOG_LOSS_IMPROVEMENT,
) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]]]:
    """Fit per-model/per-market temperature calibrators with chronological holdout."""
    if isinstance(min_train_events, bool) or not isinstance(min_train_events, int) or min_train_events < 1:
        raise ValueError("min_train_events must be a positive integer.")
    if isinstance(min_holdout_events, bool) or not isinstance(min_holdout_events, int) or min_holdout_events < 1:
        raise ValueError("min_holdout_events must be a positive integer.")
    if (
        isinstance(min_log_loss_improvement, bool)
        or not isinstance(min_log_loss_improvement, (int, float))
        or not math.isfinite(float(min_log_loss_improvement))
        or float(min_log_loss_improvement) < 0.0
    ):
        raise ValueError("min_log_loss_improvement must be finite and non-negative.")

    grouped: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    for raw in observations:
        if not isinstance(raw, Mapping):
            continue
        model_version = raw.get("model_version")
        market = raw.get("market")
        fixture_identity = raw.get("fixture_identity")
        recorded_at = raw.get("recorded_at")
        probability = _finite_probability(raw.get("probability"))
        outcome = raw.get("outcome")
        valid_recorded_at = False
        if isinstance(recorded_at, str) and recorded_at.strip():
            try:
                parsed_recorded_at = datetime.fromisoformat(
                    recorded_at.replace("Z", "+00:00")
                )
                valid_recorded_at = (
                    parsed_recorded_at.tzinfo is not None
                    and parsed_recorded_at.utcoffset() is not None
                )
            except (TypeError, ValueError, OverflowError):
                valid_recorded_at = False
        if (
            not isinstance(model_version, str) or not model_version.strip()
            or not isinstance(market, str) or not market.strip()
            or not isinstance(fixture_identity, str) or not fixture_identity.strip()
            or not valid_recorded_at
            or probability is None
            or outcome not in (0, 1, False, True)
        ):
            continue
        # Complementary/derived markets are recalculated from their primitive
        # probabilities after calibration; fitting them independently would
        # create contradictory over/under or BTTS outputs.
        if (
            market.startswith("under_")
            or market == "btts_no"
            or market.startswith("double_chance_")
            or (raw.get("sport") == "basketball" and market == "away_win")
        ):
            continue
        key = (model_version, market)
        # Each event contributes at most one observation to a market.
        group = grouped.setdefault(key, {})
        existing = group.get(fixture_identity)
        candidate = {
            "fixture_identity": fixture_identity,
            "recorded_at": recorded_at,
            "probability": probability,
            "outcome": int(outcome),
        }
        if existing is None or recorded_at < existing["recorded_at"]:
            group[fixture_identity] = candidate

    promoted: dict[str, dict[str, Any]] = {}
    diagnostics: list[dict[str, Any]] = []
    temperatures = [0.5 + index * 0.05 for index in range(71)]  # 0.50 through 4.00.

    for (model_version, market), by_fixture in sorted(grouped.items()):
        def _chronological_key(row: Mapping[str, Any]) -> tuple[float, str]:
            try:
                parsed = datetime.fromisoformat(
                    str(row["recorded_at"]).replace("Z", "+00:00")
                )
                if parsed.tzinfo is None or parsed.utcoffset() is None:
                    raise ValueError("recorded_at timezone missing")
                instant = parsed.astimezone(timezone.utc).timestamp()
            except (TypeError, ValueError, OverflowError):
                instant = float("-inf")
            return instant, str(row["fixture_identity"])

        rows = sorted(by_fixture.values(), key=_chronological_key)
        required = min_train_events + min_holdout_events
        key = f"{model_version}|{market}"
        if len(rows) < required:
            diagnostics.append({
                "key": key,
                "status": "INSUFFICIENT_HISTORY",
                "unique_events": len(rows),
                "required_events": required,
                "train_events": max(0, len(rows) - min_holdout_events),
                "holdout_events": min(len(rows), min_holdout_events),
            })
            continue

        split = len(rows) - min_holdout_events
        train, holdout = rows[:split], rows[split:]
        if len(train) < min_train_events or len(holdout) < min_holdout_events:
            diagnostics.append({
                "key": key, "status": "INSUFFICIENT_HISTORY",
                "unique_events": len(rows), "required_events": required,
                "train_events": len(train), "holdout_events": len(holdout),
            })
            continue

        best_temperature = min(
            temperatures,
            key=lambda temperature: (
                _binary_log_loss(train, temperature),
                abs(temperature - 1.0),
            ),
        )
        baseline_holdout = _binary_log_loss(holdout, 1.0)
        candidate_holdout = _binary_log_loss(holdout, best_temperature)
        improvement = baseline_holdout - candidate_holdout
        status = (
            "PROMOTED"
            if best_temperature != 1.0
            and improvement >= float(min_log_loss_improvement)
            else "NO_VALIDATED_IMPROVEMENT"
        )
        diagnostics.append({
            "key": key,
            "status": status,
            "temperature": best_temperature,
            "train_events": len(train),
            "holdout_events": len(holdout),
            "baseline_holdout_log_loss": baseline_holdout,
            "calibrated_holdout_log_loss": candidate_holdout,
            "holdout_improvement": improvement,
            "holdout_start": holdout[0]["recorded_at"],
            "holdout_end": holdout[-1]["recorded_at"],
        })
        if status == "PROMOTED":
            promoted[key] = {
                "temperature": best_temperature,
                "model_version": model_version,
                "market": market,
                "train_events": len(train),
                "holdout_events": len(holdout),
                "baseline_holdout_log_loss": baseline_holdout,
                "calibrated_holdout_log_loss": candidate_holdout,
                "holdout_improvement": improvement,
                "holdout_start": holdout[0]["recorded_at"],
                "holdout_end": holdout[-1]["recorded_at"],
            }

    return promoted, diagnostics


def calibrate_market_probabilities(
    probabilities: Mapping[str, float],
    *,
    model_version: str,
    active_calibrators: Mapping[str, Mapping[str, Any]],
) -> tuple[dict[str, float], list[str]]:
    """Apply validated calibrators while preserving mutually exclusive markets."""
    if not isinstance(probabilities, Mapping):
        raise ValueError("probabilities must be a mapping.")
    result: dict[str, float] = {}
    for market, raw in probabilities.items():
        p = _finite_probability(raw)
        if p is None:
            raise ValueError(f"Invalid probability for market {market!r}.")
        calibrator = active_calibrators.get(f"{model_version}|{market}")
        if isinstance(calibrator, Mapping):
            temperature = calibrator.get("temperature")
            if (
                isinstance(temperature, (int, float))
                and not isinstance(temperature, bool)
                and math.isfinite(float(temperature))
                and 0.25 <= float(temperature) <= 4.0
            ):
                p = apply_temperature(p, float(temperature))
        result[market] = p

    applied: list[str] = []
    prefix = f"{model_version}|"
    for key, calibrator in active_calibrators.items():
        if not isinstance(key, str) or not key.startswith(prefix) or not isinstance(calibrator, Mapping):
            continue
        market = key[len(prefix):]
        if market in probabilities and key in active_calibrators:
            raw_temperature = calibrator.get("temperature")
            if isinstance(raw_temperature, bool) or not isinstance(raw_temperature, (int, float)):
                continue
            temperature = float(raw_temperature)
            if math.isfinite(temperature) and 0.25 <= temperature <= 4.0:
                applied.append(market)

    # Rebuild market partitions from calibrated primitives rather than allowing
    # independently-calibrated related markets to contradict each other.
    if {"home_win", "draw", "away_win"}.issubset(result):
        total = result["home_win"] + result["draw"] + result["away_win"]
        if total <= 0 or not math.isfinite(total):
            raise ValueError("Calibrated 1X2 probabilities do not form a valid distribution.")
        result["home_win"] /= total
        result["draw"] /= total
        result["away_win"] /= total
        result["double_chance_1x"] = result["home_win"] + result["draw"]
        result["double_chance_x2"] = result["draw"] + result["away_win"]
        result["double_chance_12"] = result["home_win"] + result["away_win"]
    elif {"home_win", "away_win"}.issubset(result):
        home_key = f"{model_version}|home_win"
        away_key = f"{model_version}|away_win"
        if home_key in active_calibrators:
            result["away_win"] = 1.0 - result["home_win"]
        elif away_key in active_calibrators:
            result["home_win"] = 1.0 - result["away_win"]
        else:
            total = result["home_win"] + result["away_win"]
            if total <= 0 or not math.isfinite(total):
                raise ValueError("Calibrated match-result probabilities do not form a valid distribution.")
            result["home_win"] /= total
            result["away_win"] /= total

    if "btts_yes" in result and "btts_no" in result:
        if f"{model_version}|btts_yes" in active_calibrators:
            result["btts_no"] = 1.0 - result["btts_yes"]

    for market in list(result):
        if market.startswith("over_"):
            complement = "under_" + market[len("over_"):]
            if complement in result and f"{model_version}|{market}" in active_calibrators:
                result[complement] = 1.0 - result[market]
        elif market.startswith("under_"):
            complement = "over_" + market[len("under_"):]
            if complement in result and f"{model_version}|{market}" in active_calibrators:
                result[complement] = 1.0 - result[market]

    return result, sorted(set(applied))
