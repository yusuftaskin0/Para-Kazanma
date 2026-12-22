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
