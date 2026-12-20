from datetime import datetime, timezone

import pytest

from scripts.engine.data.quality import TeamHistoryQuality
from scripts.engine.errors import DataValidationError
from scripts.engine.models.basketball import BasketballPredictionModel
from scripts.engine.schemas import DataQuality, Fixture


def fixture(sport="basketball"):
    return Fixture(sport, "Home", "Away", "League", datetime(2026, 12, 20, tzinfo=timezone.utc), "sportscore", "match-2")


def history(scored, conceded, scored_std=10.0, conceded_std=9.0):
    return TeamHistoryQuality(10, datetime(2026, 12, 10, tzinfo=timezone.utc), scored, conceded, scored_std, conceded_std)


def test_basketball_model_outputs_valid_markets():
    result = BasketballPredictionModel().predict(
        fixture(), history(112, 105), history(108, 110), DataQuality(95, True)
    )
    assert result.sport == "basketball"
    assert abs(result.probabilities["home_win"] + result.probabilities["away_win"] - 1.0) < 1e-9
    total_markets = [key for key in result.probabilities if key.startswith(("over_", "under_"))]
    assert total_markets
    assert all(0 <= result.probabilities[key] <= 1 for key in total_markets)
    assert result.expected_home > 0 and result.expected_away > 0


def test_basketball_accepts_exact_minimum_quality_75():
    result = BasketballPredictionModel().predict(
        fixture(), history(112, 105), history(108, 110), DataQuality(75, True)
    )
    assert result.data_quality_score == 75


def test_basketball_rejects_ineligible_quality():
    with pytest.raises(DataValidationError):
        BasketballPredictionModel().predict(
            fixture(), history(112, 105), history(108, 110), DataQuality(79, False)
        )


def test_basketball_rejects_wrong_sport():
    with pytest.raises(DataValidationError):
        BasketballPredictionModel().predict(
            fixture("football"), history(112, 105), history(108, 110), DataQuality(95, True)
        )


def test_basketball_uses_documented_fallback_when_variance_is_missing():
    result = BasketballPredictionModel().predict(
        fixture(), TeamHistoryQuality(10, None, 112, 105), history(108, 110), DataQuality(95, True)
    )
    assert 0 <= result.probabilities["home_win"] <= 1
    assert any("Standart sapma eksikse" in warning for warning in result.warnings)


def test_basketball_total_lines_scale_to_lower_scoring_competitions():
    result = BasketballPredictionModel().predict(
        fixture(), history(65, 68), history(62, 64), DataQuality(95, True)
    )
    assert "over_119_5" in result.probabilities
    assert "under_140_5" in result.probabilities
    assert "over_220_5" not in result.probabilities
