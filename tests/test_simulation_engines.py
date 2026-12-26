from datetime import datetime, timezone

import pytest

from scripts.engine.data.quality import TeamHistoryQuality
from scripts.engine.errors import DataValidationError
from scripts.engine.models.football import FootballPredictionModel
from scripts.engine.models.basketball import BasketballPredictionModel
from scripts.engine.schemas import DataQuality, Fixture
from scripts.engine.simulation.football import FootballSimulationEngine
from scripts.engine.simulation.basketball import BasketballSimulationEngine


def test_vectorized_normal_cdf_matches_erf_to_tight_tolerance():
    import math
    import numpy as np
    from scripts.engine.simulation.common import normal_cdf_array

    values = np.linspace(-8.0, 8.0, 2001)
    expected = np.fromiter(
        (0.5 * (1.0 + math.erf(float(value) / math.sqrt(2.0))) for value in values),
        dtype=float,
        count=len(values),
    )
    actual = normal_cdf_array(values)
    assert np.max(np.abs(actual - expected)) < 8e-8
    assert np.all(np.diff(actual) >= 0.0)
    assert np.all((actual >= 0.0) & (actual <= 1.0))


def make_fixture(sport):
    return Fixture(sport, "Home", "Away", "League", datetime(2026, 12, 20, tzinfo=timezone.utc), "provider", "id-1")


def histories(sport):
    if sport == "football":
        return [1, 2, 0, 1, 2, 1], [0, 1, 1, 2, 0, 1], [1, 0, 2, 1, 1, 2], [1, 2, 0, 1, 1, 0]
    return [108, 112, 101, 115, 109, 118], [104, 107, 111, 102, 109, 105], [106, 110, 115, 103, 108, 112], [109, 105, 108, 113, 102, 107]


def test_football_simulations_are_deterministic_and_separate():
    q = DataQuality(95, True)
    h = histories("football")
    fixture = make_fixture("football")
    home = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 1.2, 0.9, 1, 1)
    away = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 1.1, 1.2, 1, 1)
    prediction = FootballPredictionModel().predict(fixture, home, away, q)
    engine = FootballSimulationEngine()
    kwargs = dict(home_scored=h[0], home_conceded=h[1], away_scored=h[2], away_conceded=h[3], seed=42, monte_carlo_runs=2000, stress_runs=1000, bootstrap_runs=500)
    first = engine.run(prediction, **kwargs)
    second = engine.run(prediction, **kwargs)
    assert first.monte_carlo.probabilities == second.monte_carlo.probabilities
    assert first.monte_carlo.runs == 2000
    assert first.stress_test.runs == 1000
    assert first.bootstrap.runs == 500
    for market in prediction.probabilities:
        assert market in first.monte_carlo.probabilities
        assert market in first.stress_test.probabilities
        assert market in first.bootstrap.probabilities


def test_basketball_simulations_are_deterministic_and_separate():
    q = DataQuality(95, True)
    h = histories("basketball")
    fixture = make_fixture("basketball")
    home = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 110, 106, 8, 7)
    away = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 108, 109, 9, 8)
    prediction = BasketballPredictionModel().predict(fixture, home, away, q)
    engine = BasketballSimulationEngine()
    kwargs = dict(
        home_scored=h[0], home_conceded=h[1], away_scored=h[2],
        away_conceded=h[3], seed=42, monte_carlo_runs=2000,
        stress_runs=1000, bootstrap_runs=500,
    )
    first = engine.run(prediction, **kwargs)
    second = engine.run(prediction, **kwargs)
    assert first.monte_carlo.probabilities == second.monte_carlo.probabilities
    assert first.monte_carlo.runs == 2000
    assert first.stress_test.runs == 1000
    assert first.bootstrap.runs == 500
    total_markets = [
        key for key in prediction.probabilities
        if key.startswith(("over_", "under_"))
    ]
    assert total_markets
    for market in prediction.probabilities:
        assert market in first.monte_carlo.probabilities
        assert market in first.stress_test.probabilities
        assert market in first.bootstrap.probabilities


def test_simulations_accept_exact_minimum_quality_80():
    fixture = make_fixture("football")
    home = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 1.2, 0.9, 1, 1)
    away = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 1.1, 1.2, 1, 1)
    prediction = FootballPredictionModel().predict(
        fixture, home, away, DataQuality(80, True)
    )
    result = FootballSimulationEngine().run(
        prediction,
        home_scored=[1, 2, 1, 0], home_conceded=[1, 0, 2, 1],
        away_scored=[1, 2, 0, 1], away_conceded=[0, 1, 2, 1],
        seed=42, monte_carlo_runs=100, stress_runs=50, bootstrap_runs=25,
    )
    assert result.monte_carlo.runs == 100


def test_simulations_reject_low_quality():
    from scripts.engine.models.common import ModelPrediction
    bad = ModelPrediction("football", "p:football:1", "test", 74, 1.0, 1.0, {"home_win": 0.5})
    with pytest.raises(DataValidationError):
        FootballSimulationEngine().run(
            bad, home_scored=[1, 2, 1], home_conceded=[1, 0, 2],
            away_scored=[1, 2, 0], away_conceded=[0, 1, 2],
            monte_carlo_runs=10, stress_runs=10, bootstrap_runs=10,
        )


def test_football_bootstrap_uses_exact_truncated_poisson_probabilities():
    import numpy as np
    from scripts.engine.simulation.football import _poisson_pmf_matrix
    from scripts.engine.models.football import FootballPredictionModel

    rates = np.array([0.05, 1.25, 2.75, 5.5])
    actual = _poisson_pmf_matrix(rates, FootballPredictionModel.GOAL_CAP)
    expected = np.vstack([
        np.asarray(FootballPredictionModel._poisson_pmf(float(rate), FootballPredictionModel.GOAL_CAP))
        for rate in rates
    ])
    assert np.allclose(actual, expected, rtol=1e-12, atol=1e-12)
    assert np.allclose(actual.sum(axis=1), 1.0, rtol=0.0, atol=1e-12)


def test_both_sports_use_worst_case_four_corner_stress():
    q = DataQuality(95, True)
    football_fixture = make_fixture("football")
    football_home = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 1.2, 0.9, 1, 1)
    football_away = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 1.1, 1.2, 1, 1)
    football_prediction = FootballPredictionModel().predict(
        football_fixture, football_home, football_away, q
    )
    fh = histories("football")
    football_result = FootballSimulationEngine().run(
        football_prediction, home_scored=fh[0], home_conceded=fh[1],
        away_scored=fh[2], away_conceded=fh[3], seed=11,
        monte_carlo_runs=400, stress_runs=400, bootstrap_runs=200,
    )
    assert football_result.stress_test.method == "four_corner_worst_case_rate_stress"
    assert set(football_prediction.probabilities).issubset(football_result.stress_test.probabilities)
    assert all(0.0 <= value <= 1.0 for value in football_result.stress_test.probabilities.values())

    basketball_fixture = make_fixture("basketball")
    basketball_home = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 110, 106, 8, 7)
    basketball_away = TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 108, 109, 9, 8)
    basketball_prediction = BasketballPredictionModel().predict(
        basketball_fixture, basketball_home, basketball_away, q
    )
    bh = histories("basketball")
    basketball_result = BasketballSimulationEngine().run(
        basketball_prediction, home_scored=bh[0], home_conceded=bh[1],
        away_scored=bh[2], away_conceded=bh[3], seed=11,
        monte_carlo_runs=400, stress_runs=400, bootstrap_runs=200,
    )
    assert basketball_result.stress_test.method == "four_corner_worst_case_score_stress"
    assert set(basketball_prediction.probabilities).issubset(basketball_result.stress_test.probabilities)
    assert all(0.0 <= value <= 1.0 for value in basketball_result.stress_test.probabilities.values())



def test_football_simulations_include_all_new_score_derived_markets():
    q = DataQuality(95, True)
    h = histories("football")
    prediction = FootballPredictionModel().predict(
        make_fixture("football"),
        TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 1.8, 0.9, 1, 1),
        TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), 1.2, 1.4, 1, 1),
        q,
    )
    result = FootballSimulationEngine().run(
        prediction,
        home_scored=h[0],
        home_conceded=h[1],
        away_scored=h[2],
        away_conceded=h[3],
        seed=731,
        monte_carlo_runs=4000,
        stress_runs=2000,
        bootstrap_runs=500,
    )
    required = {
        "total_goals_range_0_1",
        "total_goals_range_2_3",
        "total_goals_range_4_5",
        "home_goals_over_0_5",
        "home_goals_under_0_5",
        "away_goals_over_1_5",
        "away_goals_under_1_5",
        "total_goals_odd",
        "total_goals_even",
    }
    for block in (result.monte_carlo, result.stress_test, result.bootstrap):
        assert required.issubset(block.probabilities)
        assert all(0.0 <= block.probabilities[key] <= 1.0 for key in required)

    # Monte Carlo and bootstrap estimate complementary event probabilities.
    # Stress stores a separate worst-case lower bound for each market, so the
    # weakest odd and weakest even scenarios need not be the same scenario.
    for block in (result.monte_carlo, result.bootstrap):
        assert abs(
            block.probabilities["total_goals_odd"]
            + block.probabilities["total_goals_even"] - 1.0
        ) < 1e-9
