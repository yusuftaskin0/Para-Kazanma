"""Football Monte Carlo, randomized stress testing and bootstrap."""
from __future__ import annotations

import math
import numpy as np

from ..errors import DataValidationError
from ..models.common import ModelPrediction
from .common import (
    SimulationBundle, SimulationResult, football_outcome_probabilities,
    history_array, percentile_intervals, validate_counts, validate_prediction,
)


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
        mc_probs = football_outcome_probabilities(mc_home, mc_away)
        mc_probs["over_2_5"] = float(np.mean(mc_home + mc_away >= 3))
        mc = SimulationResult(
            "monte_carlo_poisson", monte_carlo_runs, mc_probs, {},
            int(streams[0].generate_state(1)[0]),
            ("Ev ve deplasman golleri bağımsız Poisson kabul edilir.",),
        )

        # 2) Stress: each run independently perturbs both scoring rates by
        # +/-15%; this is a sensitivity envelope, not an injury forecast.
        home_factor = rng_stress.uniform(0.85, 1.15, stress_runs)
        away_factor = rng_stress.uniform(0.85, 1.15, stress_runs)
        stress_home = rng_stress.poisson(np.maximum(0.05, home_rate * home_factor))
        stress_away = rng_stress.poisson(np.maximum(0.05, away_rate * away_factor))
        stress_probs = football_outcome_probabilities(stress_home, stress_away)
        stress_probs["over_2_5"] = float(np.mean(stress_home + stress_away >= 3))
        stress = SimulationResult(
            "randomized_rate_stress", stress_runs, stress_probs, {},
            int(streams[1].generate_state(1)[0]),
            ("Her iki takımın gol oranı bağımsız olarak ±%15 değiştirilir; aralık varsayımsaldır.",),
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
        # Approximate each resampled parameter set's conditional probabilities
        # using a continuity-corrected normal approximation to the Skellam
        # goal difference; this yields a distribution of probabilities rather
        # than misleading percentiles of single binary match outcomes.
        def normal_cdf_array(z: np.ndarray) -> np.ndarray:
            return 0.5 * (1.0 + np.fromiter((math.erf(float(v) / np.sqrt(2.0)) for v in z), dtype=float, count=len(z)))

        total_rate_b = home_rate_b + away_rate_b
        margin_sd_b = np.sqrt(np.maximum(total_rate_b, 1e-9))
        home_win_b = 1.0 - normal_cdf_array((0.5 - (home_rate_b - away_rate_b)) / margin_sd_b)
        draw_b = normal_cdf_array((0.5 - (home_rate_b - away_rate_b)) / margin_sd_b) - normal_cdf_array((-0.5 - (home_rate_b - away_rate_b)) / margin_sd_b)
        away_win_b = np.clip(1.0 - home_win_b - draw_b, 0.0, 1.0)
        over_b = 1.0 - np.exp(-total_rate_b) * (1.0 + total_rate_b + (total_rate_b ** 2) / 2.0)
        boot_samples = {
            "home_win": home_win_b,
            "draw": draw_b,
            "away_win": away_win_b,
            "over_2_5": over_b,
        }
        boot_probs = {key: float(np.mean(values)) for key, values in boot_samples.items()}
        bootstrap = SimulationResult(
            "nonparametric_history_bootstrap_predictive", bootstrap_runs,
            boot_probs, percentile_intervals(boot_samples),
            int(streams[2].generate_state(1)[0]),
            ("Geçmiş maç skorları yerine aktarılan ham takım gözlemleri yeniden örneklenir.",),
        )
        return SimulationBundle("football", prediction.fixture_identity, mc, stress, bootstrap, seed)
