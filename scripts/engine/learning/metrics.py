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
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in observations:
        key = (str(row.get("sport", "unknown")), str(row.get("competition", "unknown")),
               str(row.get("market", "unknown")))
        groups[key].append(row)
    return {
        "|".join(key): calculate_metrics(rows)
        for key, rows in sorted(groups.items())
    }
