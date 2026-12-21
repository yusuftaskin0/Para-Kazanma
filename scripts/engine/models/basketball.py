"""Points-and-margin normal model for basketball only."""
from __future__ import annotations

import math

from ..data.quality import TeamHistoryQuality
from ..errors import DataValidationError
from ..schemas import DataQuality, Fixture
from .common import ModelPrediction, finite_nonnegative, require_sample, validate_model_inputs


class BasketballPredictionModel:
    VERSION = "basketball-normal-1.0"

    def __init__(self, *, home_advantage_points: float = 2.5) -> None:
        if isinstance(home_advantage_points, bool) or not math.isfinite(float(home_advantage_points)):
            raise DataValidationError("home_advantage_points sonlu sayı olmalıdır.")
        self.home_advantage_points = float(home_advantage_points)

    @staticmethod
    def _team_stats(value: TeamHistoryQuality, label: str) -> tuple[float, float, float, float]:
        if not isinstance(value, TeamHistoryQuality):
            raise DataValidationError(f"{label} TeamHistoryQuality olmalıdır.")
        require_sample(value.matches, label)
        scored = finite_nonnegative(value.scored_mean, f"{label}.scored_mean")
        conceded = finite_nonnegative(value.conceded_mean, f"{label}.conceded_mean")
        # If a provider does not expose dispersion, use a conservative,
        # explicit fallback rather than blocking an otherwise eligible fixture.
        scored_std = (
            max(8.0, scored * 0.10)
            if value.scored_std is None
            else finite_nonnegative(value.scored_std, f"{label}.scored_std")
        )
        conceded_std = (
            max(8.0, conceded * 0.10)
            if value.conceded_std is None
            else finite_nonnegative(value.conceded_std, f"{label}.conceded_std")
        )
        return scored, conceded, scored_std, conceded_std

    @staticmethod
    def _normal_cdf(value: float, mean: float, sd: float) -> float:
        if sd <= 0:
            return 1.0 if value >= mean else 0.0
        return 0.5 * (1.0 + math.erf((value - mean) / (sd * math.sqrt(2.0))))

    def predict(
        self,
        fixture: Fixture,
        home_history: TeamHistoryQuality,
        away_history: TeamHistoryQuality,
        quality: DataQuality,
    ) -> ModelPrediction:
        validate_model_inputs(fixture, quality, "basketball")
        hs, hc, hss, hcs = self._team_stats(home_history, "home_history")
        aws, awc, awss, awcs = self._team_stats(away_history, "away_history")

        home_mean = max(0.0, (hs + awc) / 2.0 + self.home_advantage_points)
        away_mean = max(0.0, (aws + hc) / 2.0)
        # Combine scoring and opponent-conceding variation; impose a modest
        # floor so small/zero sample variance cannot create false certainty.
        home_sd = max(6.0, math.sqrt((hss * hss + awcs * awcs) / 2.0))
        away_sd = max(6.0, math.sqrt((awss * awss + hcs * hcs) / 2.0))
        margin_mean = home_mean - away_mean
        margin_sd = math.sqrt(home_sd * home_sd + away_sd * away_sd)
        total_mean = home_mean + away_mean
        total_sd = margin_sd

        home_win = 1.0 - self._normal_cdf(0.0, margin_mean, margin_sd)
        away_win = 1.0 - home_win
        markets = {"home_win": home_win, "away_win": away_win}
        for line in (-10.5, -5.5, -3.5, 3.5, 5.5, 10.5):
            key = str(line).replace("-", "minus_").replace(".", "_")
            # P(home margin > line), the probability home covers that handicap.
            markets[f"home_margin_over_{key}"] = 1.0 - self._normal_cdf(line, margin_mean, margin_sd)
        # Competition scoring ranges differ. Anchor total markets to the
        # fixture's expected combined score, not a universal NBA total range.
        total_center = round(total_mean / 5.0) * 5.0
        total_lines = sorted({
            max(0.5, total_center - 10.5),
            max(0.5, total_center - 5.5),
            total_center + 5.5,
            total_center + 10.5,
        })
        for line in total_lines:
            key = f"{line:.1f}".replace(".", "_")
            under = self._normal_cdf(line, total_mean, total_sd)
            markets[f"under_{key}"] = under
            markets[f"over_{key}"] = 1.0 - under

        warnings = (
            "Takım skor ortalamaları ile rakibin yediği sayı ortalamaları eşit ağırlıkla birleştirilmiştir.",
            "Standart sapma eksikse açıkça varsayılan, temkinli %10/8 sayı tabanı kullanılır.",
            "Normal dağılım yaklaşımı, sabit 2.5 sayı saha avantajı ve en az 6 sayı standart sapma tabanı varsayar.",
            "Uzatma, tempo, kadro, sakatlık ve lig bazlı düzeltmeler bu temel sürümde bulunmaz.",
        )
        return ModelPrediction(
            sport="basketball",
            fixture_identity=fixture.identity,
            model_version=self.VERSION,
            data_quality_score=quality.score,
            expected_home=home_mean,
            expected_away=away_mean,
            probabilities=markets,
            warnings=warnings,
        )
