"""Proper scoring rules and calibration metrics for settled predictions."""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Any, Iterable

from ..errors import DataValidationError

_EPS = 1e-15


def _finite_probability(value: Any) -> float:
    if isinstance(value, bool):
        raise DataValidationError("Olasılık boolean olamaz.")
    try:
        p = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DataValidationError("Olasılık sayısal olmalıdır.") from exc
    if not math.isfinite(p) or not 0.0 <= p <= 1.0:
        raise DataValidationError("Olasılık 0-1 aralığında olmalıdır.")
    return p


def calculate_metrics(observations: Iterable[dict[str, Any]], *, bins: int = 10) -> dict[str, Any]:
    """Calculate binary Brier, log loss, accuracy and equal-width calibration.

    Each row is one evaluated market observation with probability, binary
    outcome, sport, competition and market identifiers. Several markets from
    one fixture may be correlated; observation counts are not independent
    fixture counts and aggregate metrics are descriptive, not confidence
    intervals over independent matches.
    """
    if isinstance(bins, bool) or not isinstance(bins, int) or not 2 <= bins <= 20:
        raise DataValidationError("Kalibrasyon dilim sayısı 2-20 arasında olmalıdır.")
    rows = list(observations)
    if not rows:
        return {"count": 0, "brier": None, "log_loss": None, "accuracy": None, "calibration": []}
    parsed: list[dict[str, Any]] = []
    for row in rows:
        if not isinstance(row, dict):
            raise DataValidationError("Metrik gözlemi nesne olmalıdır.")
        p = _finite_probability(row.get("probability"))
        outcome = row.get("outcome")
        if outcome not in (0, 1, False, True):
            raise DataValidationError("Sonuç 0 veya 1 olmalıdır.")
        parsed.append({**row, "probability": p, "outcome": int(outcome)})

    brier = sum((r["probability"] - r["outcome"]) ** 2 for r in parsed) / len(parsed)
    log_loss = -sum(
        r["outcome"] * math.log(min(1 - _EPS, max(_EPS, r["probability"])))
        + (1 - r["outcome"]) * math.log(min(1 - _EPS, max(_EPS, 1 - r["probability"])))
        for r in parsed
    ) / len(parsed)
    accuracy = sum((r["probability"] >= 0.5) == bool(r["outcome"]) for r in parsed) / len(parsed)

    calibration = []
    for index in range(bins):
        lower, upper = index / bins, (index + 1) / bins
        members = [r for r in parsed if lower <= r["probability"] < upper or (index == bins - 1 and r["probability"] == 1.0)]
        if members:
            calibration.append({
                "bin": index, "lower": lower, "upper": upper,
                "count": len(members),
                "mean_probability": sum(r["probability"] for r in members) / len(members),
                "observed_frequency": sum(r["outcome"] for r in members) / len(members),
            })
    return {"count": len(parsed), "brier": brier, "log_loss": log_loss,
            "accuracy": accuracy, "calibration": calibration}


def grouped_metrics(observations: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Calculate metrics without mixing forecasts from different model versions."""
    groups: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in observations:
        model_version = str(row.get("model_version") or "unknown").strip() or "unknown"
        key = (
            str(row.get("sport", "unknown")),
            str(row.get("competition", "unknown")),
            str(row.get("market", "unknown")),
            model_version,
        )
        groups[key].append(row)
    return {
        "|".join(key): calculate_metrics(rows)
        for key, rows in sorted(groups.items())
    }


def calculate_winner_metrics(
    observations: Iterable[dict[str, Any]], *, bins: int = 10
) -> dict[str, Any]:
    """Score one complete match-winner distribution per settled fixture.

    Football uses home/draw/away; basketball uses home/away. Incomplete or
    malformed distributions are excluded rather than inferred from a subset
    of markets. Confidence intervals are Wilson intervals over fixtures,
    never over correlated market rows.
    """
    if isinstance(bins, bool) or not isinstance(bins, int) or not 2 <= bins <= 20:
        raise DataValidationError("Kazanan güven dilimi sayısı 2-20 arasında olmalıdır.")
    grouped: dict[str, dict[str, Any]] = defaultdict(dict)
    excluded = 0
    for index, row in enumerate(observations):
        if not isinstance(row, dict):
            excluded += 1
            continue
        sport = row.get("sport")
        market = row.get("market")
        prediction_id = row.get("prediction_id")
        if not isinstance(prediction_id, str) or not prediction_id:
            fixture_identity = row.get("fixture_identity")
            prediction_id = (
                str(fixture_identity) if isinstance(fixture_identity, str) and fixture_identity
                else f"invalid-row-{index}"
            )
        required = (
            ("home_win", "draw", "away_win") if sport == "football"
            else ("home_win", "away_win") if sport == "basketball"
            else ()
        )
        if not required or market not in required:
            continue
        if market in grouped[prediction_id]:
            grouped[prediction_id]["_duplicate_market"] = True
        else:
            grouped[prediction_id][market] = row

    parsed: list[dict[str, Any]] = []
    for market_rows in grouped.values():
        if market_rows.get("_duplicate_market"):
            excluded += 1
            continue
        first = next(iter(market_rows.values()), None)
        if not isinstance(first, dict):
            excluded += 1
            continue
        sport = first.get("sport")
        required = (
            ("home_win", "draw", "away_win") if sport == "football"
            else ("home_win", "away_win") if sport == "basketball"
            else ()
        )
        if not required or not all(market in market_rows for market in required):
            excluded += 1
            continue
        probabilities: dict[str, float] = {}
        outcomes: dict[str, int] = {}
        valid = True
        for market in required:
            row = market_rows[market]
            if row.get("sport") != sport or row.get("outcome") not in (0, 1, False, True):
                valid = False
                break
            try:
                probabilities[market] = _finite_probability(row.get("probability"))
            except DataValidationError:
                valid = False
                break
            outcomes[market] = int(bool(row["outcome"]))
        if not valid or sum(outcomes.values()) != 1:
            excluded += 1
            continue
        if not math.isclose(sum(probabilities.values()), 1.0, rel_tol=0.0, abs_tol=0.02):
            excluded += 1
            continue
        selected = max(required, key=lambda market: probabilities[market])
        actual = next(market for market in required if outcomes[market] == 1)
        parsed.append({
            "sport": sport,
            "correct": selected == actual,
            "top_probability": probabilities[selected],
            "actual_probability": probabilities[actual],
            "brier": sum(
                (probabilities[market] - outcomes[market]) ** 2
                for market in required
            ) / len(required),
            "log_loss": -math.log(max(_EPS, probabilities[actual])),
        })

    def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
        count = len(rows)
        if not count:
            return {
                "count": 0, "accuracy": None, "accuracy_ci_95": None,
                "mean_top_probability": None, "brier": None,
                "log_loss": None, "confidence_calibration": [],
            }
        correct = sum(bool(row["correct"]) for row in rows)
        accuracy = correct / count
        z = 1.959963984540054
        denominator = 1.0 + z * z / count
        center = (accuracy + z * z / (2.0 * count)) / denominator
        margin = (
            z * math.sqrt(
                accuracy * (1.0 - accuracy) / count
                + z * z / (4.0 * count * count)
            ) / denominator
        )
        calibration = []
        for index in range(bins):
            lower, upper = index / bins, (index + 1) / bins
            members = [
                row for row in rows
                if lower <= row["top_probability"] < upper
                or (index == bins - 1 and row["top_probability"] == 1.0)
            ]
            if members:
                calibration.append({
                    "bin": index,
                    "lower": lower,
                    "upper": upper,
                    "count": len(members),
                    "mean_probability": sum(row["top_probability"] for row in members) / len(members),
                    "observed_frequency": sum(bool(row["correct"]) for row in members) / len(members),
                })
        return {
            "count": count,
            "accuracy": accuracy,
            "accuracy_ci_95": [max(0.0, center - margin), min(1.0, center + margin)],
            "mean_top_probability": sum(row["top_probability"] for row in rows) / count,
            "brier": sum(row["brier"] for row in rows) / count,
            "log_loss": sum(row["log_loss"] for row in rows) / count,
            "confidence_calibration": calibration,
        }

    by_sport = {
        sport: summarize([row for row in parsed if row["sport"] == sport])
        for sport in ("football", "basketball")
    }
    confidence_threshold_performance = {}
    for threshold in (0.70, 0.80):
        selected = [row for row in parsed if row["top_probability"] >= threshold]
        confidence_threshold_performance[f"{threshold:.2f}"] = {
            "threshold": threshold,
            "overall": summarize(selected),
            "by_sport": {
                sport: summarize([row for row in selected if row["sport"] == sport])
                for sport in ("football", "basketball")
            },
        }
    return {
        **summarize(parsed),
        "by_sport": by_sport,
        "confidence_threshold_performance": confidence_threshold_performance,
        "excluded_incomplete_or_invalid_fixtures": excluded,
        "definition": (
            "Bir maç tek gözlemdir. Futbolda home/draw/away, basketbolda home/away "
            "tam dağılımı ve doğrulanmış tek sonuç gerekir. Bu, bahis hit-rate/ROI değildir."
        ),
    }
