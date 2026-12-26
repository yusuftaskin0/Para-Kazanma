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



def test_football_model_derives_full_match_goal_bands_team_totals_and_parity():
    result = FootballPredictionModel().predict(
        fixture(), history(1.8, 0.9), history(1.2, 1.4), DataQuality(95, True)
    )
    markets = result.probabilities

    expected = {
        "total_goals_range_0_1",
        "total_goals_range_2_3",
        "total_goals_range_4_5",
        "home_goals_over_0_5",
        "home_goals_under_0_5",
        "away_goals_over_1_5",
        "away_goals_under_1_5",
        "total_goals_odd",
        "total_goals_even",
        "over_4_5",
        "under_4_5",
    }
    assert expected.issubset(markets)
    assert abs(markets["total_goals_odd"] + markets["total_goals_even"] - 1.0) < 1e-12
    assert abs(markets["home_goals_over_0_5"] + markets["home_goals_under_0_5"] - 1.0) < 1e-12
    assert abs(markets["away_goals_over_1_5"] + markets["away_goals_under_1_5"] - 1.0) < 1e-12
    assert sum(markets[key] for key in (
        "total_goals_range_0_1",
        "total_goals_range_2_3",
        "total_goals_range_4_5",
    )) <= 1.0
    assert all(0.0 <= markets[key] <= 1.0 for key in expected)
