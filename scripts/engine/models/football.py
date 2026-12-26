"""Deterministic Poisson goal model for football only."""
from __future__ import annotations

import math

from ..data.quality import TeamHistoryQuality
from ..errors import DataValidationError
from ..schemas import DataQuality, Fixture
from .common import ModelPrediction, finite_nonnegative, require_sample, validate_model_inputs


class FootballPredictionModel:
    VERSION = "football-poisson-1.1"
    GOAL_CAP = 12

    def __init__(self, *, home_advantage: float = 1.08) -> None:
        if isinstance(home_advantage, bool) or not math.isfinite(float(home_advantage)) or home_advantage <= 0:
            raise DataValidationError("home_advantage pozitif ve sonlu olmalıdır.")
        self.home_advantage = float(home_advantage)

    @staticmethod
    def _poisson_pmf(rate: float, cap: int) -> list[float]:
        values = [math.exp(-rate)]
        for k in range(1, cap + 1):
            values.append(values[-1] * rate / k)
        total = sum(values)
        if total <= 0 or not math.isfinite(total):
            raise DataValidationError("Poisson dağılımı hesaplanamadı.")
        return [value / total for value in values]

    @staticmethod
    def _history(value: TeamHistoryQuality, label: str) -> tuple[float, float]:
        if not isinstance(value, TeamHistoryQuality):
            raise DataValidationError(f"{label} TeamHistoryQuality olmalıdır.")
        require_sample(value.matches, label)
        scored = finite_nonnegative(value.scored_mean, f"{label}.scored_mean")
        conceded = finite_nonnegative(value.conceded_mean, f"{label}.conceded_mean")
        return scored, conceded

    def predict(
        self,
        fixture: Fixture,
        home_history: TeamHistoryQuality,
        away_history: TeamHistoryQuality,
        quality: DataQuality,
    ) -> ModelPrediction:
        validate_model_inputs(fixture, quality, "football")
        home_scored, home_conceded = self._history(home_history, "home_history")
        away_scored, away_conceded = self._history(away_history, "away_history")

        home_rate = max(0.05, ((home_scored + away_conceded) / 2.0) * self.home_advantage)
        away_rate = max(0.05, (away_scored + home_conceded) / 2.0)
        home_p = self._poisson_pmf(home_rate, self.GOAL_CAP)
        away_p = self._poisson_pmf(away_rate, self.GOAL_CAP)

        home_win = draw = away_win = btts = 0.0
        totals = [0.0] * (2 * self.GOAL_CAP + 1)
        for h, hp in enumerate(home_p):
            for a, ap in enumerate(away_p):
                probability = hp * ap
                if h > a:
                    home_win += probability
                elif h == a:
                    draw += probability
                else:
                    away_win += probability
                if h > 0 and a > 0:
                    btts += probability
                totals[h + a] += probability

        markets = {
            "home_win": home_win,
            "draw": draw,
            "away_win": away_win,
            "double_chance_1x": home_win + draw,
            "double_chance_x2": draw + away_win,
            "double_chance_12": home_win + away_win,
            "btts_yes": btts,
            "btts_no": 1.0 - btts,
            "total_goals_odd": sum(
                probability for goals, probability in enumerate(totals) if goals % 2 == 1
            ),
            "total_goals_even": sum(
                probability for goals, probability in enumerate(totals) if goals % 2 == 0
            ),
        }
        # Full-match team totals and goal bands are derived directly from the
        # same joint Poisson score matrix; no first-half or corner estimates.
        for line in (0.5, 1.5, 2.5, 3.5):
            key = str(line).replace(".", "_")
            home_under = sum(prob for goals, prob in enumerate(home_p) if goals < line)
            away_under = sum(prob for goals, prob in enumerate(away_p) if goals < line)
            markets[f"home_goals_under_{key}"] = home_under
            markets[f"home_goals_over_{key}"] = 1.0 - home_under
            markets[f"away_goals_under_{key}"] = away_under
            markets[f"away_goals_over_{key}"] = 1.0 - away_under
        for low, high in ((0, 1), (2, 3), (4, 5)):
            markets[f"total_goals_range_{low}_{high}"] = sum(
                prob for goals, prob in enumerate(totals) if low <= goals <= high
            )
        for line in (1.5, 2.5, 3.5, 4.5):
            under = sum(prob for goals, prob in enumerate(totals) if goals < line)
            key = str(line).replace(".", "_")
            markets[f"under_{key}"] = under
            markets[f"over_{key}"] = 1.0 - under

        # Numerical round-off guard; 1X2 is a mutually exclusive partition.
        outcome_total = markets["home_win"] + markets["draw"] + markets["away_win"]
        if outcome_total <= 0:
            raise DataValidationError("1X2 olasılıkları hesaplanamadı.")
        for key in ("home_win", "draw", "away_win"):
            markets[key] /= outcome_total

        warnings = (
            "Gol oranları takımın attığı gol ve rakibin yediği gol ortalamalarının eşit ağırlıklı birleşimidir.",
            "Lig ortalaması, xG, kadro/sakatlık ve rakip gücü düzeltmeleri bu temel sürümde yer almaz.",
            "Poisson varsayımı ve 12 gol dağılım sınırı model belirsizliği taşır.",
            "Tam maç takım gol toplamı, gol aralığı ve tek/çift pazarları aynı bağımsız Poisson skor matrisinden türetilir.",
        )
        return ModelPrediction(
            sport="football",
            fixture_identity=fixture.identity,
            model_version=self.VERSION,
            data_quality_score=quality.score,
            expected_home=home_rate,
            expected_away=away_rate,
            probabilities=markets,
            warnings=warnings,
        )
