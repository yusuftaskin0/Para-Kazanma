"""Football Monte Carlo, randomized stress testing and bootstrap."""
from __future__ import annotations

import math
from typing import Iterable

import numpy as np

from ..errors import DataValidationError
from ..models.common import ModelPrediction
from .common import (
    SimulationBundle, SimulationResult, football_outcome_probabilities,
    history_array, normal_cdf_array, percentile_intervals, validate_counts, validate_prediction,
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




def _team_total_market_line(market: str) -> tuple[str, str, float] | None:
    parts = market.split("_")
    if (
        len(parts) != 5
        or parts[0] not in {"home", "away"}
        or parts[1] != "goals"
        or parts[2] not in {"over", "under"}
        or not parts[3].isdigit()
        or parts[4] not in {"0", "5"}
    ):
        return None
    return parts[0], parts[2], float(f"{parts[3]}.{parts[4]}")


def _total_goal_range(market: str) -> tuple[int, int] | None:
    parts = market.split("_")
    if (
        len(parts) != 5
        or parts[:3] != ["total", "goals", "range"]
        or not parts[3].isdigit()
        or not parts[4].isdigit()
    ):
        return None
    low, high = int(parts[3]), int(parts[4])
    return (low, high) if 0 <= low <= high <= 24 else None

def _football_market_probabilities(
    home: np.ndarray, away: np.ndarray, market_keys: Iterable[str]
) -> dict[str, float]:
    """Calculate every market requested by the football prediction model."""
    outcomes = football_outcome_probabilities(home, away)
    total = home + away
    home_win = home > away
    draw = home == away
    away_win = away > home
    btts = (home > 0) & (away > 0)
    derived = {
        "double_chance_1x": float(np.mean(home_win | draw)),
        "double_chance_x2": float(np.mean(away_win | draw)),
        "double_chance_12": float(np.mean(home_win | away_win)),
        "btts_yes": float(np.mean(btts)),
        "btts_no": float(np.mean(~btts)),
        "total_goals_odd": float(np.mean(total % 2 == 1)),
        "total_goals_even": float(np.mean(total % 2 == 0)),
    }
    for market in market_keys:
        if market in derived:
            outcomes[market] = derived[market]
            continue
        parsed = _total_market_line(market) if isinstance(market, str) else None
        if parsed is not None:
            direction, line = parsed
            outcomes[market] = (
                float(np.mean(total > line))
                if direction == "over" else float(np.mean(total < line))
            )
            continue
        team_total = _team_total_market_line(market) if isinstance(market, str) else None
        if team_total is not None:
            team, direction, line = team_total
            scores = home if team == "home" else away
            outcomes[market] = (
                float(np.mean(scores > line))
                if direction == "over" else float(np.mean(scores < line))
            )
            continue
        goal_range = _total_goal_range(market) if isinstance(market, str) else None
        if goal_range is not None:
            low, high = goal_range
            outcomes[market] = float(np.mean((total >= low) & (total <= high)))
    return outcomes


def _poisson_cdf_array(rate: np.ndarray, max_goals: int) -> np.ndarray:
    """Vectorized P(Poisson(rate) <= max_goals)."""
    cumulative = np.exp(-rate)
    term = cumulative.copy()
    for goals in range(1, max_goals + 1):
        term = term * rate / goals
        cumulative = cumulative + term
    return np.clip(cumulative, 0.0, 1.0)


def _poisson_pmf_matrix(rate: np.ndarray, max_goals: int) -> np.ndarray:
    """Return normalized, truncated Poisson PMFs for a vector of rates."""
    rates = np.asarray(rate, dtype=float)
    if rates.ndim != 1 or not np.all(np.isfinite(rates)) or np.any(rates <= 0):
        raise DataValidationError("Bootstrap Poisson oranları pozitif ve sonlu olmalıdır.")
    pmf = np.empty((len(rates), max_goals + 1), dtype=float)
    pmf[:, 0] = np.exp(-rates)
    for goals in range(1, max_goals + 1):
        pmf[:, goals] = pmf[:, goals - 1] * rates / goals
    totals = pmf.sum(axis=1)
    if np.any(~np.isfinite(totals)) or np.any(totals <= 0):
        raise DataValidationError("Bootstrap Poisson olasılıkları normalize edilemedi.")
    pmf /= totals[:, None]
    return pmf


class FootballSimulationEngine:
    """Poisson goal simulations with three independent random streams."""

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
        validate_prediction(prediction, "football")
        validate_counts(monte_carlo_runs, stress_runs, bootstrap_runs)
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise DataValidationError("seed negatif olmayan tam sayı olmalıdır.")
        hs = history_array(home_scored, "home_scored")
        hc = history_array(home_conceded, "home_conceded")
        aws = history_array(away_scored, "away_scored")
        awc = history_array(away_conceded, "away_conceded")
        home_rate, away_rate = prediction.expected_home, prediction.expected_away
        if home_rate <= 0 or away_rate <= 0:
            raise DataValidationError("Futbol beklenen gol oranları pozitif olmalıdır.")

        streams = np.random.SeedSequence(seed).spawn(3)
        rng_mc, rng_stress, rng_boot = (np.random.default_rng(s) for s in streams)

        # 1) Baseline Monte Carlo: independent Poisson goal counts.
        mc_home = rng_mc.poisson(home_rate, monte_carlo_runs)
        mc_away = rng_mc.poisson(away_rate, monte_carlo_runs)
        mc_probs = _football_market_probabilities(
            mc_home, mc_away, prediction.probabilities.keys()
        )
        mc = SimulationResult(
            "monte_carlo_poisson", monte_carlo_runs, mc_probs, {},
            int(streams[0].generate_state(1)[0]),
            ("Ev ve deplasman golleri bağımsız Poisson kabul edilir.",),
        )

        # 2) Stress: evaluate all four adverse/favorable rate-shock corners.
        # The reported probability is the weakest scenario, not the average
        # of a random shock mixture that could hide an adverse sensitivity.
        scenario_runs = [stress_runs // 4] * 4
        for index in range(stress_runs % 4):
            scenario_runs[index] += 1
        scenario_probabilities = []
        for (home_factor, away_factor), runs in zip(
            ((0.85, 0.85), (0.85, 1.15), (1.15, 0.85), (1.15, 1.15)),
            scenario_runs,
        ):
            if runs <= 0:
                continue
            stress_home = rng_stress.poisson(max(0.05, home_rate * home_factor), runs)
            stress_away = rng_stress.poisson(max(0.05, away_rate * away_factor), runs)
            scenario_probabilities.append(
                _football_market_probabilities(
                    stress_home, stress_away, prediction.probabilities.keys()
                )
            )
        stress_probs = {
            market: min(values[market] for values in scenario_probabilities if market in values)
            for market in prediction.probabilities
            if any(market in values for values in scenario_probabilities)
        }
        stress = SimulationResult(
            "four_corner_worst_case_rate_stress", stress_runs, stress_probs, {},
            int(streams[1].generate_state(1)[0]),
            ("Gol oranları dört ±%15 şok köşesinde ayrı hesaplanır; her pazar için en düşük senaryo olasılığı raporlanır. Bu bir sakatlık tahmini değildir.",),
        )

        # 3) Bootstrap: resample observed team match values with replacement,
        # refit the two scoring rates, then draw one predictive match per fit.
        n = bootstrap_runs
        hs_b = rng_boot.choice(hs, size=(n, len(hs)), replace=True).mean(axis=1)
        hc_b = rng_boot.choice(hc, size=(n, len(hc)), replace=True).mean(axis=1)
        aws_b = rng_boot.choice(aws, size=(n, len(aws)), replace=True).mean(axis=1)
        awc_b = rng_boot.choice(awc, size=(n, len(awc)), replace=True).mean(axis=1)
        home_rate_b = np.maximum(0.05, ((hs_b + awc_b) / 2.0) * (home_rate / max(0.05, (np.mean(hs) + np.mean(awc)) / 2.0)))
        away_rate_b = np.maximum(0.05, ((aws_b + hc_b) / 2.0) * (away_rate / max(0.05, (np.mean(aws) + np.mean(hc)) / 2.0)))
        # Compute exact conditional market probabilities for every bootstrap
        # parameter draw using the same discrete Poisson score model as the
        # production predictor. This avoids the former normal/Skellam
        # approximation and preserves integer-goal, draw and half-line logic.
        home_pmf_b = _poisson_pmf_matrix(home_rate_b, 12)
        away_pmf_b = _poisson_pmf_matrix(away_rate_b, 12)
        away_cdf_b = np.cumsum(away_pmf_b, axis=1)
        total_pmf_b = np.zeros((n, 25), dtype=float)
        for home_goals in range(13):
            for away_goals in range(13):
                total_pmf_b[:, home_goals + away_goals] += (
                    home_pmf_b[:, home_goals] * away_pmf_b[:, away_goals]
                )
        home_win_b = np.zeros(n, dtype=float)
        draw_b = np.zeros(n, dtype=float)
        for goals in range(13):
            draw_b += home_pmf_b[:, goals] * away_pmf_b[:, goals]
            if goals:
                home_win_b += home_pmf_b[:, goals] * away_cdf_b[:, goals - 1]
        away_win_b = np.clip(1.0 - home_win_b - draw_b, 0.0, 1.0)
        btts_b = (
            (1.0 - home_pmf_b[:, 0])
            * (1.0 - away_pmf_b[:, 0])
        )
        boot_samples = {
            "home_win": home_win_b,
            "draw": draw_b,
            "away_win": away_win_b,
        }
        for market in prediction.probabilities:
            if market == "double_chance_1x":
                boot_samples[market] = home_win_b + draw_b
            elif market == "double_chance_x2":
                boot_samples[market] = away_win_b + draw_b
            elif market == "double_chance_12":
                boot_samples[market] = home_win_b + away_win_b
            elif market == "btts_yes":
                boot_samples[market] = btts_b
            elif market == "btts_no":
                boot_samples[market] = 1.0 - btts_b
            elif market == "total_goals_odd":
                boot_samples[market] = total_pmf_b[:, 1::2].sum(axis=1)
            elif market == "total_goals_even":
                boot_samples[market] = total_pmf_b[:, 0::2].sum(axis=1)
            else:
                team_total = _team_total_market_line(market) if isinstance(market, str) else None
                if team_total is not None:
                    team, direction, line = team_total
                    pmf = home_pmf_b if team == "home" else away_pmf_b
                    score_values = np.arange(13)
                    selected = score_values > line if direction == "over" else score_values < line
                    boot_samples[market] = pmf[:, selected].sum(axis=1)
                    continue
                goal_range = _total_goal_range(market) if isinstance(market, str) else None
                if goal_range is not None:
                    low, high = goal_range
                    boot_samples[market] = total_pmf_b[:, low:high + 1].sum(axis=1)
                    continue
                parsed = _total_market_line(market) if isinstance(market, str) else None
                if parsed is None:
                    continue
                direction, line = parsed
                under_b = np.zeros(n, dtype=float)
                for home_goals in range(13):
                    max_away_goals = math.ceil(line - home_goals) - 1
                    if max_away_goals >= 0:
                        under_b += (
                            home_pmf_b[:, home_goals]
                            * away_cdf_b[:, min(max_away_goals, 12)]
                        )
                boot_samples[market] = under_b if direction == "under" else 1.0 - under_b
        boot_probs = {key: float(np.mean(values)) for key, values in boot_samples.items()}
        bootstrap = SimulationResult(
            "nonparametric_history_bootstrap_predictive", bootstrap_runs,
            boot_probs, percentile_intervals(boot_samples),
            int(streams[2].generate_state(1)[0]),
            ("Geçmiş maç skorları yerine aktarılan ham takım gözlemleri yeniden örneklenir.",),
        )
        return SimulationBundle("football", prediction.fixture_identity, mc, stress, bootstrap, seed)
