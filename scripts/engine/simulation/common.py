"""Shared simulation validation and immutable result records."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np

from ..config import DEFAULT_MIN_DATA_QUALITY
from ..errors import DataValidationError
from ..models.common import ModelPrediction


@dataclass(frozen=True, slots=True)
class SimulationResult:
    method: str
    runs: int
    probabilities: Mapping[str, float]
    intervals_95: Mapping[str, tuple[float, float]]
    seed: int
    assumptions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.runs <= 0:
            raise DataValidationError("Simülasyon tekrar sayısı pozitif olmalıdır.")
        if not self.method:
            raise DataValidationError("Simülasyon yöntemi boş olamaz.")
        for key, value in self.probabilities.items():
            if not math.isfinite(float(value)) or not 0 <= value <= 1:
                raise DataValidationError(f"{key} simülasyon olasılığı geçersiz.")
        for key, bounds in self.intervals_95.items():
            if len(bounds) != 2 or not 0 <= bounds[0] <= bounds[1] <= 1:
                raise DataValidationError(f"{key} güven aralığı geçersiz.")


@dataclass(frozen=True, slots=True)
class SimulationBundle:
    sport: str
    fixture_identity: str
    monte_carlo: SimulationResult
    stress_test: SimulationResult
    bootstrap: SimulationResult
    seed: int

    def __post_init__(self) -> None:
        if self.sport not in {"football", "basketball"}:
            raise DataValidationError("Simülasyon spor türü geçersiz.")
        if not self.fixture_identity.strip():
            raise DataValidationError("Simülasyon fikstür kimliği boş olamaz.")


def validate_prediction(prediction: ModelPrediction, sport: str) -> None:
    if not isinstance(prediction, ModelPrediction) or prediction.sport != sport:
        raise DataValidationError(f"{sport} simülasyonu için aynı sporun ModelPrediction çıktısı gerekli.")
    if prediction.data_quality_score < DEFAULT_MIN_DATA_QUALITY:
        raise DataValidationError(
            f"Kalite puanı {DEFAULT_MIN_DATA_QUALITY} altında; simülasyon çalıştırılmadı."
        )


def validate_counts(monte_carlo_runs: int, stress_runs: int, bootstrap_runs: int) -> None:
    for name, value in (
        ("monte_carlo_runs", monte_carlo_runs),
        ("stress_runs", stress_runs),
        ("bootstrap_runs", bootstrap_runs),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise DataValidationError(f"{name} pozitif tam sayı olmalıdır.")


def history_array(values: Sequence[float], name: str, minimum: int = 3) -> np.ndarray:
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise DataValidationError(f"{name} geçmiş değer dizisi olmalıdır.")
    try:
        array = np.asarray(values, dtype=float)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DataValidationError(f"{name} sayısal geçmiş içermelidir.") from exc
    if array.ndim != 1 or len(array) < minimum:
        raise DataValidationError(f"{name} en az {minimum} gözlem içermelidir.")
    if not np.all(np.isfinite(array)) or np.any(array < 0):
        raise DataValidationError(f"{name} negatif olmayan sonlu değerler içermelidir.")
    return array


def binary_outcome_probabilities(home: np.ndarray, away: np.ndarray) -> dict[str, float]:
    if len(home) == 0 or len(home) != len(away):
        raise DataValidationError("Simülasyon skor dizileri boş veya uyumsuz.")
    if np.any(home == away):
        raise DataValidationError("Nihai skor simülasyonunda beraberlik bulunamaz; spor modelini kontrol edin.")
    home_win = float(np.mean(home > away))
    return {"home_win": home_win, "away_win": 1.0 - home_win}


def football_outcome_probabilities(home: np.ndarray, away: np.ndarray) -> dict[str, float]:
    if len(home) == 0 or len(home) != len(away):
        raise DataValidationError("Simülasyon skor dizileri boş veya uyumsuz.")
    home_win = float(np.mean(home > away))
    draw = float(np.mean(home == away))
    away_win = float(np.mean(home < away))
    total = home_win + draw + away_win
    return {"home_win": home_win / total, "draw": draw / total, "away_win": away_win / total}


def normal_cdf_array(values: np.ndarray) -> np.ndarray:
    """Fast vectorized standard-normal CDF (maximum absolute error < 8e-8).

    Abramowitz-Stegun 7.1.26 avoids Python-level per-element math.erf loops
    while retaining effectively identical probabilities for bootstrap runs.
    """
    z = np.asarray(values, dtype=float)
    absolute = np.abs(z)
    t = 1.0 / (1.0 + 0.2316419 * absolute)
    density = 0.3989422804014327 * np.exp(-0.5 * absolute * absolute)
    tail = density * t * (
        0.319381530 + t * (
            -0.356563782 + t * (
                1.781477937 + t * (
                    -1.821255978 + t * 1.330274429
                )
            )
        )
    )
    return np.where(z >= 0.0, 1.0 - tail, tail)


def percentile_intervals(samples: Mapping[str, np.ndarray]) -> dict[str, tuple[float, float]]:
    result = {}
    for key, values in samples.items():
        low, high = np.percentile(values, [2.5, 97.5])
        result[key] = (float(low), float(high))
    return result
