"""Basketball Monte Carlo, randomized stress testing and bootstrap."""
from __future__ import annotations

import math
import numpy as np

from ..errors import DataValidationError
from ..models.common import ModelPrediction
from .common import (
    SimulationBundle, SimulationResult, binary_outcome_probabilities,
    history_array, percentile_intervals, validate_counts, validate_prediction,
)


def _total_market_line(market: str) -> tuple[str, float] | None:
    parts = market.split("_")
    if (
        len(parts) != 3
        or parts[0] not in {"over", "under"}
        or not parts[1].isdigit()
        or parts[2] not in {"0", "5"}
    ):
        return None
    return parts[0], float(f"{parts[1]}.{parts[2]}")


def _margin_market_line(market: str) -> float | None:
    import re
    match = re.fullmatch(
        r"home_margin_over_(minus_)?(\d+)_(0|5)", market
    )
    if not match:
        return None
    value = float(f"{match.group(2)}.{match.group(3)}")
    return -value if match.group(1) else value


class BasketballSimulationEngine:
    """Normal-score simulations with separate independent random streams."""

    @staticmethod
    def _resolve_overtime_ties(home: np.ndarray, away: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
        # Regulation ties are resolved by a simplified one-point overtime
        # winner draw; final basketball results cannot remain tied.
        tied = np.flatnonzero(home == away)
        if len(tied):
            home_wins = rng.integers(0, 2, size=len(tied)).astype(bool)
            home[tied[home_wins]] += 1
            away[tied[~home_wins]] += 1
        return home, away

    def run(
        self,
        prediction: ModelPrediction,
        *,
        home_scored: list[float],
        home_conceded: list[float],
        away_scored: list[float],
        away_conceded: list[float],
        seed: int = 731,
        monte_carlo_runs: int = 500_000,
        stress_runs: int = 250_000,
        bootstrap_runs: int = 50_000,
    ) -> SimulationBundle:
        validate_prediction(prediction, "basketball")
        validate_counts(monte_carlo_runs, stress_runs, bootstrap_runs)
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise DataValidationError("seed negatif olmayan tam sayı olmalıdır.")
        hs = history_array(home_scored, "home_scored")
        hc = history_array(home_conceded, "home_conceded")
        aws = history_array(away_scored, "away_scored")
        awc = history_array(away_conceded, "away_conceded")
        streams = np.random.SeedSequence(seed).spawn(3)
        rng_mc, rng_stress, rng_boot = (np.random.default_rng(s) for s in streams)

        home_sd = max(6.0, float(np.std(hs, ddof=1)), float(np.std(awc, ddof=1)))
        away_sd = max(6.0, float(np.std(aws, ddof=1)), float(np.std(hc, ddof=1)))
        total_sd = float(np.sqrt(home_sd ** 2 + away_sd ** 2))

        # 1) Baseline Monte Carlo.
        mc_home = np.maximum(0, np.rint(rng_mc.normal(prediction.expected_home, home_sd, monte_carlo_runs)))
        mc_away = np.maximum(0, np.rint(rng_mc.normal(prediction.expected_away, away_sd, monte_carlo_runs)))
        mc_home, mc_away = self._resolve_overtime_ties(mc_home, mc_away, rng_mc)
        mc_probs = binary_outcome_probabilities(mc_home, mc_away)
        mc_total = mc_home + mc_away
        mc_margin = mc_home - mc_away
        for market in prediction.probabilities:
            parsed = _total_market_line(market)
            if parsed is not None:
                direction, line = parsed
                mc_probs[market] = (
                    float(np.mean(mc_total > line))
                    if direction == "over" else float(np.mean(mc_total < line))
                )
                continue
            margin_line = _margin_market_line(market)
            if margin_line is not None:
                mc_probs[market] = float(np.mean(mc_margin > margin_line))
        mc = SimulationResult(
            "monte_carlo_normal_score", monte_carlo_runs, mc_probs, {},
            int(streams[0].generate_state(1)[0]),
            ("Skorlar normal dağılımdan örneklenip en yakın tam sayıya yuvarlanır.",),
        )

        # 2) Stress: expected scores perturbed by independent +/-10%.
        home_factor = rng_stress.uniform(0.90, 1.10, stress_runs)
        away_factor = rng_stress.uniform(0.90, 1.10, stress_runs)
        stress_home = np.maximum(0, np.rint(rng_stress.normal(prediction.expected_home * home_factor, home_sd)))
        stress_away = np.maximum(0, np.rint(rng_stress.normal(prediction.expected_away * away_factor, away_sd)))
        stress_home, stress_away = self._resolve_overtime_ties(stress_home, stress_away, rng_stress)
        stress_probs = binary_outcome_probabilities(stress_home, stress_away)
        stress_total = stress_home + stress_away
        stress_margin = stress_home - stress_away
        for market in prediction.probabilities:
            parsed = _total_market_line(market)
            if parsed is not None:
                direction, line = parsed
                stress_probs[market] = (
                    float(np.mean(stress_total > line))
                    if direction == "over" else float(np.mean(stress_total < line))
                )
                continue
            margin_line = _margin_market_line(market)
            if margin_line is not None:
                stress_probs[market] = float(np.mean(stress_margin > margin_line))
        stress = SimulationResult(
            "randomized_score_stress", stress_runs, stress_probs, {},
            int(streams[1].generate_state(1)[0]),
            ("Her iki takımın beklenen sayısı bağımsız olarak ±%10 değiştirilir; aralık varsayımsaldır.",),
        )

        # 3) Nonparametric bootstrap of all four raw team-history arrays.
        n = bootstrap_runs
        hs_b = rng_boot.choice(hs, size=(n, len(hs)), replace=True)
        hc_b = rng_boot.choice(hc, size=(n, len(hc)), replace=True)
        aws_b = rng_boot.choice(aws, size=(n, len(aws)), replace=True)
        awc_b = rng_boot.choice(awc, size=(n, len(awc)), replace=True)
        home_advantage = prediction.expected_home - (float(np.mean(hs)) + float(np.mean(awc))) / 2.0
        home_mean_b = np.maximum(0.0, (hs_b.mean(axis=1) + awc_b.mean(axis=1)) / 2.0 + home_advantage)
        away_mean_b = np.maximum(0.0, (aws_b.mean(axis=1) + hc_b.mean(axis=1)) / 2.0)
        boot_home_sd = np.maximum(6.0, np.sqrt((hs_b.var(axis=1, ddof=1) + awc_b.var(axis=1, ddof=1)) / 2.0))
        boot_away_sd = np.maximum(6.0, np.sqrt((aws_b.var(axis=1, ddof=1) + hc_b.var(axis=1, ddof=1)) / 2.0))
        # Bootstrap distribution of conditional probabilities, not percentiles
        # of individual binary match outcomes.
        margin_mean_b = home_mean_b - away_mean_b
        margin_sd_b = np.sqrt(boot_home_sd ** 2 + boot_away_sd ** 2)
        total_mean_b = home_mean_b + away_mean_b
        total_sd_b = margin_sd_b
        home_win_b = 0.5 * (1.0 + np.fromiter(
            (math.erf(float(v) / math.sqrt(2.0)) for v in margin_mean_b / margin_sd_b),
            dtype=float, count=n
        ))
        boot_samples = {
            "home_win": home_win_b,
            "away_win": 1.0 - home_win_b,
        }
        for market in prediction.probabilities:
            margin_line = _margin_market_line(market)
            if margin_line is not None:
                boot_samples[market] = 0.5 * (
                    1.0 + np.fromiter(
                        (
                            math.erf(float(v) / math.sqrt(2.0))
                            for v in (margin_mean_b - margin_line) / margin_sd_b
                        ),
                        dtype=float, count=n
                    )
                )
        for market in prediction.probabilities:
            parsed = _total_market_line(market)
            if parsed is None:
                continue
            direction, line = parsed
            under_b = 0.5 * (1.0 + np.fromiter(
                (math.erf(float(v) / math.sqrt(2.0)) for v in (line - total_mean_b) / total_sd_b),
                dtype=float, count=n
            ))
            boot_samples[market] = under_b if direction == "under" else 1.0 - under_b
        boot_probs = {key: float(np.mean(values)) for key, values in boot_samples.items()}
        bootstrap = SimulationResult(
            "nonparametric_history_bootstrap_predictive", bootstrap_runs,
            boot_probs, percentile_intervals(boot_samples),
            int(streams[2].generate_state(1)[0]),
            ("Ham skor ve yenilen sayı geçmişleri bağımsız olarak yeniden örneklenir.",),
        )
        return SimulationBundle("basketball", prediction.fixture_identity, mc, stress, bootstrap, seed)
