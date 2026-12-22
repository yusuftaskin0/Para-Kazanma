from datetime import datetime, timezone

import pytest

from scripts.engine.data.quality import TeamHistoryQuality
from scripts.engine.errors import DataValidationError
from scripts.engine.models.football import FootballPredictionModel
from scripts.engine.schemas import DataQuality, Fixture


def fixture(sport="football"):
    return Fixture(sport, "Home", "Away", "League", datetime(2026, 12, 20, tzinfo=timezone.utc), "sportscore", "match-1")


def history(scored, conceded):
    return TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), scored, conceded, 1.0, 1.0)


def test_football_model_outputs_valid_markets():
    result = FootballPredictionModel().predict(
        fixture(), history(1.8, 0.9), history(1.2, 1.4), DataQuality(95, True)
    )
    assert result.sport == "football"
    assert abs(sum(result.probabilities[k] for k in ("home_win", "draw", "away_win")) - 1.0) < 1e-9
    assert 0 <= result.probabilities["over_2_5"] <= 1
    assert result.expected_home > 0 and result.expected_away > 0


def test_football_accepts_exact_minimum_quality_80():
    result = FootballPredictionModel().predict(
        fixture(), history(1.8, 0.9), history(1.2, 1.4), DataQuality(80, True)
    )
    assert result.data_quality_score == 80


def test_football_rejects_ineligible_quality():
    with pytest.raises(DataValidationError):
        FootballPredictionModel().predict(
            fixture(), history(1.8, 0.9), history(1.2, 1.4), DataQuality(79, False)
        )


def test_football_rejects_wrong_sport():
    with pytest.raises(DataValidationError):
        FootballPredictionModel().predict(
            fixture("basketball"), history(1.8, 0.9), history(1.2, 1.4), DataQuality(95, True)
        )


def test_football_rejects_missing_sample():
    with pytest.raises(DataValidationError):
        FootballPredictionModel().predict(
            fixture(), TeamHistoryQuality(2, None, 1.0, 1.0), history(1.2, 1.4), DataQuality(95, True)
        )
