"""League/market evidence from unique settled fixtures and verified picks.

Forecast quality and realised betting returns are intentionally reported
separately. Small samples are never labelled as a proven edge.
"""
from __future__ import annotations

import hashlib
import math
from collections import defaultdict
from typing import Any, Iterable, Mapping

import numpy as np

from .metrics import calculate_metrics


def _wilson_interval(successes: int, total: int, z: float = 1.959963984540054) -> list[float] | None:
    if total <= 0:
        return None
    rate = successes / total
    denominator = 1.0 + z * z / total
    center = (rate + z * z / (2.0 * total)) / denominator
    margin = z * math.sqrt(
        rate * (1.0 - rate) / total + z * z / (4.0 * total * total)
    ) / denominator
    return [max(0.0, center - margin), min(1.0, center + margin)]


def _valid_probability(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    result = float(value)
    return result if math.isfinite(result) and 0.0 <= result <= 1.0 else None


def _valid_timestamp(value: Any) -> str:
    return str(value or "")


def _binary_log_loss(probabilities: list[float], outcomes: list[int]) -> float:
    epsilon = 1e-15
    total = 0.0
    for probability, outcome in zip(probabilities, outcomes):
        p = min(1.0 - epsilon, max(epsilon, probability))
        total -= outcome * math.log(p) + (1 - outcome) * math.log(1.0 - p)
    return total / len(outcomes) if outcomes else math.nan


def _bootstrap_roi_interval(returns: list[float], key: str, runs: int = 5000) -> list[float] | None:
    if len(returns) < 2:
        return None
    seed = int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:8], "big")
    rng = np.random.default_rng(seed)
    values = np.asarray(returns, dtype=float)
    sampled = rng.choice(values, size=(runs, len(values)), replace=True).mean(axis=1)
    low, high = np.percentile(sampled, [2.5, 97.5])
    return [float(low), float(high)]


def evaluate_league_market_evidence(
    observations: Iterable[Mapping[str, Any]],
    recommendations: Iterable[Mapping[str, Any]],
    settlements: Iterable[Mapping[str, Any]],
    *,
    minimum_train_fixtures: int = 30,
    minimum_holdout_fixtures: int = 30,
    minimum_qualified_bets: int = 30,
    bootstrap_runs: int = 5000,
) -> dict[str, Any]:
    """Evaluate league/market forecast quality and verified-bet ROI separately."""
    for name, value in (
        ("minimum_train_fixtures", minimum_train_fixtures),
        ("minimum_holdout_fixtures", minimum_holdout_fixtures),
        ("minimum_qualified_bets", minimum_qualified_bets),
        ("bootstrap_runs", bootstrap_runs),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer.")

    forecasts: dict[tuple[str, str, str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    conflicted: dict[tuple[str, str, str, str], set[str]] = defaultdict(set)
    for raw in observations:
        if not isinstance(raw, Mapping):
            continue
        sport, competition, market, model_version = (
            raw.get("sport"), raw.get("competition"), raw.get("market"),
            raw.get("model_version"),
        )
        identity = raw.get("fixture_identity")
        probability = _valid_probability(raw.get("probability"))
        outcome = raw.get("outcome")
        if (
            sport not in {"football", "basketball"}
            or not isinstance(competition, str) or not competition.strip()
            or not isinstance(market, str) or not market.strip()
            or not isinstance(model_version, str) or not model_version.strip()
            or not isinstance(identity, str) or not identity.strip()
            or probability is None
            or outcome not in (0, 1, False, True)
        ):
            continue
        key = (sport, competition.strip(), market, model_version.strip())
        candidate = {
            "fixture_identity": identity,
            "probability": probability,
            "outcome": int(outcome),
            "recorded_at": _valid_timestamp(raw.get("recorded_at")),
            "kickoff": _valid_timestamp(raw.get("kickoff")),
        }
        previous = forecasts[key].get(identity)
        if previous is None and identity not in conflicted[key]:
            forecasts[key][identity] = candidate
        elif previous is not None and (
            previous["probability"] != candidate["probability"]
            or previous["outcome"] != candidate["outcome"]
        ):
            forecasts[key].pop(identity, None)
            conflicted[key].add(identity)

    settled_by_identity: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for settlement in settlements:
        if (
            isinstance(settlement, Mapping)
            and settlement.get("status") == "SETTLED"
            and isinstance(settlement.get("fixture_identity"), str)
        ):
            settled_by_identity[settlement["fixture_identity"]].append(settlement)

    bet_rows: dict[tuple[str, str, str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    conflicted_bets: dict[tuple[str, str, str, str], set[str]] = defaultdict(set)
    for row in recommendations:
        if not isinstance(row, Mapping):
            continue
        sport, competition, market, model_version = (
            row.get("sport"), row.get("competition"), row.get("market"),
            row.get("model_version"),
        )
        identity = row.get("fixture_identity")
        odds = row.get("decimal_odds")
        if (
            row.get("status") != "RECOMMENDED"
            or row.get("gates_passed") is not True
            or sport not in {"football", "basketball"}
            or not isinstance(competition, str) or not competition.strip()
            or not isinstance(market, str) or not market.strip()
            or not isinstance(model_version, str) or not model_version.strip()
            or not isinstance(identity, str) or not identity.strip()
            or isinstance(odds, bool) or not isinstance(odds, (int, float))
            or not math.isfinite(float(odds)) or float(odds) <= 1.0
        ):
            continue
        matching_settlements = settled_by_identity.get(identity, [])
        if len(matching_settlements) != 1:
            continue
        actual = matching_settlements[0].get("actual_outcomes")
        if not isinstance(actual, Mapping) or market not in actual:
            continue
        outcome = actual.get(market)
        if outcome not in (0, 1, False, True):
            continue
        key = (sport, competition.strip(), market, model_version.strip())
        candidate = {
            "fixture_identity": identity,
            "outcome": int(outcome),
            "decimal_odds": float(odds),
        }
        previous = bet_rows[key].get(identity)
        if previous is None and identity not in conflicted_bets[key]:
            bet_rows[key][identity] = candidate
        elif previous is not None and previous != candidate:
            bet_rows[key].pop(identity, None)
            conflicted_bets[key].add(identity)

    all_keys = sorted(
        key for key in (set(forecasts) | set(bet_rows))
        if forecasts.get(key) or bet_rows.get(key)
    )
    segments: list[dict[str, Any]] = []
    for key in all_keys:
        sport, competition, market, model_version = key
        rows = sorted(
            forecasts.get(key, {}).values(),
            key=lambda row: (row["recorded_at"], row["kickoff"], row["fixture_identity"]),
        )
        metric_rows = [
            {"probability": row["probability"], "outcome": row["outcome"]}
            for row in rows
        ]
        metrics = calculate_metrics(metric_rows) if metric_rows else {
            "count": 0, "brier": None, "log_loss": None, "accuracy": None, "calibration": []
        }
        predicted_hits = sum(
            (row["probability"] >= 0.5) == bool(row["outcome"]) for row in rows
        )
        accuracy_ci = _wilson_interval(predicted_hits, len(rows))
        mean_probability = (
            sum(row["probability"] for row in rows) / len(rows) if rows else None
        )
        observed_rate = (
            sum(row["outcome"] for row in rows) / len(rows) if rows else None
        )

        holdout: dict[str, Any] = {
            "status": "INSUFFICIENT_HOLDOUT_SAMPLE",
            "train_fixtures": 0,
            "holdout_fixtures": 0,
            "model_log_loss": None,
            "baseline_log_loss": None,
            "log_loss_improvement": None,
            "model_brier": None,
            "baseline_brier": None,
            "brier_improvement": None,
        }
        required = minimum_train_fixtures + minimum_holdout_fixtures
        if len(rows) >= required:
            split = len(rows) - minimum_holdout_fixtures
            train_rows, holdout_rows = rows[:split], rows[split:]
            baseline_probability = (
                sum(row["outcome"] for row in train_rows) + 1.0
            ) / (len(train_rows) + 2.0)
            holdout_probabilities = [row["probability"] for row in holdout_rows]
            holdout_outcomes = [row["outcome"] for row in holdout_rows]
            model_metrics = calculate_metrics([
                {"probability": p, "outcome": y}
                for p, y in zip(holdout_probabilities, holdout_outcomes)
            ])
            baseline_brier = sum(
                (baseline_probability - outcome) ** 2 for outcome in holdout_outcomes
            ) / len(holdout_outcomes)
            baseline_log_loss = _binary_log_loss(
                [baseline_probability] * len(holdout_outcomes), holdout_outcomes
            )
            log_improvement = baseline_log_loss - float(model_metrics["log_loss"])
            brier_improvement = baseline_brier - float(model_metrics["brier"])
            holdout = {
                "status": (
                    "HOLDOUT_BEATS_TRAIN_BASELINE"
                    if log_improvement >= 0.005 and brier_improvement >= 0.005
                    else "NO_VALIDATED_IMPROVEMENT"
                ),
                "train_fixtures": len(train_rows),
                "holdout_fixtures": len(holdout_rows),
                "model_log_loss": float(model_metrics["log_loss"]),
                "baseline_log_loss": baseline_log_loss,
                "log_loss_improvement": log_improvement,
                "model_brier": float(model_metrics["brier"]),
                "baseline_brier": baseline_brier,
                "brier_improvement": brier_improvement,
            }

        bets = list(bet_rows.get(key, {}).values())
        returns = [
            row["decimal_odds"] - 1.0 if row["outcome"] else -1.0
            for row in bets
        ]
        wins = sum(row["outcome"] for row in bets)
        net_units = sum(returns)
        roi = net_units / len(returns) if returns else None
        roi_ci = (
            _bootstrap_roi_interval(returns, "|".join(key), runs=bootstrap_runs)
            if len(returns) >= minimum_qualified_bets else None
        )
        bet_status = (
            "INSUFFICIENT_QUALIFIED_BETS"
            if len(bets) < minimum_qualified_bets
            else "POSITIVE_ROI_CONFIDENCE_INTERVAL"
            if roi_ci is not None and roi_ci[0] > 0.0
            else "NO_POSITIVE_ROI_EVIDENCE"
        )
        segments.append({
            "sport": sport,
            "competition": competition,
            "market": market,
            "model_version": model_version,
            "unique_settled_fixtures": len(rows),
            "market_observations": len(rows),
            "mean_probability": mean_probability,
            "observed_rate": observed_rate,
            "calibration_gap": (
                observed_rate - mean_probability
                if observed_rate is not None and mean_probability is not None else None
            ),
            "accuracy": metrics.get("accuracy"),
            "accuracy_ci_95": accuracy_ci,
            "brier": metrics.get("brier"),
            "log_loss": metrics.get("log_loss"),
            "holdout": holdout,
            "qualified_bets_settled": len(bets),
            "qualified_bet_wins": wins,
            "qualified_bet_losses": len(bets) - wins,
            "qualified_bet_hit_rate": wins / len(bets) if bets else None,
            "qualified_bet_roi": roi,
            "qualified_bet_roi_ci_95": roi_ci,
            "qualified_bet_net_units": net_units if bets else None,
            "qualified_bet_evidence_status": bet_status,
        })

    segments.sort(
        key=lambda row: (
            row["sport"],
            -int(row["unique_settled_fixtures"]),
            row["competition"],
            row["market"],
        )
    )
    return {
        "minimum_train_fixtures": minimum_train_fixtures,
        "minimum_holdout_fixtures": minimum_holdout_fixtures,
        "minimum_qualified_bets_for_roi_evidence": minimum_qualified_bets,
        "bootstrap_runs": bootstrap_runs,
        "segment_count": len(segments),
        "holdout_edge_segments": sum(
            row["holdout"]["status"] == "HOLDOUT_BEATS_TRAIN_BASELINE"
            for row in segments
        ),
        "positive_roi_evidence_segments": sum(
            row["qualified_bet_evidence_status"] == "POSITIVE_ROI_CONFIDENCE_INTERVAL"
            for row in segments
        ),
        "segments": segments,
        "interpretation": (
            "Lig/pazar tahmin sinyali yalnızca en az 30 eğitim ve 30 kronolojik holdout "
            "fikstüründe hem log-loss hem Brier train-baseline değerini en az 0.005 "
            "iyileştirirse işaretlenir. Gerçek bahis performansı ayrı tutulur ve "
            "yalnızca tüm kapılardan geçmiş, sonuçlanmış benzersiz önerilerde 5.000 "
            "tekrarlı ROI bootstrap %95 aralığının alt sınırı sıfırın üzerindeyse "
            "pozitif kanıt olarak işaretlenir. Bu eşikler garanti veya kesin gelecek "
            "başarısı anlamına gelmez."
        ),
    }
