"""Basketball model using recency-weighted form and shrunk venue splits.

The feed currently supplies finished scores and match context, but not a
consistently validated possession/box-score feed. This model therefore uses
only verified score-derived features and reports the missing advanced inputs.
"""
from __future__ import annotations

import math

from ..data.quality import TeamHistoryQuality
from ..errors import DataValidationError
from ..schemas import DataQuality, Fixture
from .common import ModelPrediction, finite_nonnegative, require_sample, validate_model_inputs


class BasketballPredictionModel:
    VERSION = "basketball-form-venue-2.0"
    VENUE_PRIOR_MATCHES = 5.0
    MAX_VENUE_WEIGHT = 0.65

    def __init__(self, *, home_advantage_points: float = 2.0) -> None:
        if (
            isinstance(home_advantage_points, bool)
            or not math.isfinite(float(home_advantage_points))
            or not 0.0 <= float(home_advantage_points) <= 6.0
        ):
            raise DataValidationError("home_advantage_points 0-6 arasında sonlu sayı olmalıdır.")
        self.home_advantage_points = float(home_advantage_points)

    @staticmethod
    def _team_stats(value: TeamHistoryQuality, label: str) -> tuple[float, float, float, float]:
        if not isinstance(value, TeamHistoryQuality):
            raise DataValidationError(f"{label} TeamHistoryQuality olmalıdır.")
        require_sample(value.matches, label)
        scored = finite_nonnegative(value.scored_mean, f"{label}.scored_mean")
        conceded = finite_nonnegative(value.conceded_mean, f"{label}.conceded_mean")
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
    def _recent_blend(overall: float, recent: float | None, label: str) -> float:
        if recent is None:
            return overall
        return finite_nonnegative(recent, label) * 0.65 + overall * 0.35

    @classmethod
    def _venue_shrink(
        cls, baseline: float, venue_value: float | None, venue_matches: int, label: str
    ) -> float:
        if isinstance(venue_matches, bool) or not isinstance(venue_matches, int):
            raise DataValidationError(f"{label} venue match count tam sayı olmalıdır.")
        if venue_matches < 0:
            raise DataValidationError(f"{label} venue match count negatif olamaz.")
        if venue_value is None or venue_matches == 0:
            return baseline
        venue = finite_nonnegative(venue_value, label)
        weight = min(cls.MAX_VENUE_WEIGHT, venue_matches / (venue_matches + cls.VENUE_PRIOR_MATCHES))
        return baseline * (1.0 - weight) + venue * weight

    @staticmethod
    def _normal_cdf(value: float, mean: float, sd: float) -> float:
        if sd <= 0.0:
            return 1.0 if value >= mean else 0.0
        z = (value - mean) / (sd * math.sqrt(2.0))
        return 0.5 * (1.0 + math.erf(z))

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

        # Recency weighting adapts to form without discarding the full sample.
        home_attack_recent = self._recent_blend(
            hs, home_history.weighted_scored_mean, "home_history.weighted_scored_mean"
        )
        home_defence_recent = self._recent_blend(
            hc, home_history.weighted_conceded_mean, "home_history.weighted_conceded_mean"
        )
        away_attack_recent = self._recent_blend(
            aws, away_history.weighted_scored_mean, "away_history.weighted_scored_mean"
        )
        away_defence_recent = self._recent_blend(
            awc, away_history.weighted_conceded_mean, "away_history.weighted_conceded_mean"
        )

        # Venue splits are shrunk toward the overall recent baseline. Small
        # venue samples therefore cannot dominate the forecast.
        home_attack = self._venue_shrink(
            home_attack_recent, home_history.home_scored_mean,
            home_history.home_matches, "home_history.home_scored_mean",
        )
        home_defence_allowance = self._venue_shrink(
            home_defence_recent, home_history.home_conceded_mean,
            home_history.home_matches, "home_history.home_conceded_mean",
        )
        away_attack = self._venue_shrink(
            away_attack_recent, away_history.away_scored_mean,
            away_history.away_matches, "away_history.away_scored_mean",
        )
        away_defence_allowance = self._venue_shrink(
            away_defence_recent, away_history.away_conceded_mean,
            away_history.away_matches, "away_history.away_conceded_mean",
        )

        # Blend each team's attack with the opponent's defence. A modest home
        # prior is retained; no unverified league or player adjustments are made.
        home_mean = max(
            0.0, 0.55 * home_attack + 0.45 * away_defence_allowance
            + self.home_advantage_points,
        )
        away_mean = max(
            0.0, 0.55 * away_attack + 0.45 * home_defence_allowance,
        )

        # The same score-volatility construction is used by the simulation
        # engine, so pre-match probabilities and Monte Carlo share assumptions.
        home_sd = max(8.0, math.sqrt((hss * hss + awcs * awcs) / 2.0))
        away_sd = max(8.0, math.sqrt((awss * awss + hcs * hcs) / 2.0))
        margin_mean = home_mean - away_mean
        margin_sd = math.sqrt(home_sd * home_sd + away_sd * away_sd)
        total_mean = home_mean + away_mean
        total_sd = margin_sd

        home_win = 1.0 - self._normal_cdf(0.0, margin_mean, margin_sd)
        away_win = 1.0 - home_win
        markets = {"home_win": home_win, "away_win": away_win}

        for line in (-10.5, -5.5, -3.5, 3.5, 5.5, 10.5):
            key = str(line).replace("-", "minus_").replace(".", "_")
            markets[f"home_margin_over_{key}"] = (
                1.0 - self._normal_cdf(line, margin_mean, margin_sd)
            )

        # Lines are anchored to this game's expected total, not a universal
        # NBA range; half-point lines avoid push outcomes.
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
            "Model sürümü form-venue-2.0: son maçlara üstel ağırlık ve ev/deplasman skor ayrımı kullanılır.",
            "Venue ortalamaları küçük örneklemlerde beş maçlık genel ortalama önceliğine doğru daraltılır.",
            "Beklenen sayı, hücum ortalaması ile rakibin aynı saha bağlamındaki savunma ortalamasının 55/45 birleşimidir.",
            "Sayı varyansı geçmiş skorların standart sapmasından hesaplanır; normal skor dağılımı ve bağımsız takım skorları varsayılır.",
            "Standart sapma eksikse en az 8 sayı veya skor ortalamasının %10'u taban varsayım olarak kullanılır.",
            "Topa sahip olma, hücum ribaundu, asist, top kaybı, oyuncu kadrosu ve sakatlık verileri doğrulanmış akışta bulunmadığından modele eklenmez.",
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
