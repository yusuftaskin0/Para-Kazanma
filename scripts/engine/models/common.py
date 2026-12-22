"""Shared, sport-neutral model contracts and numerical validation."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Mapping

from ..config import DEFAULT_MIN_DATA_QUALITY
from ..errors import DataValidationError
from ..schemas import DataQuality, Fixture


@dataclass(frozen=True, slots=True)
class ModelPrediction:
    sport: str
    fixture_identity: str
    model_version: str
    data_quality_score: int
    expected_home: float
    expected_away: float
    probabilities: Mapping[str, float]
    warnings: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.sport not in {"football", "basketball"}:
            raise DataValidationError("ModelPrediction spor alanı geçersiz.")
        if not self.fixture_identity.strip() or not self.model_version.strip():
            raise DataValidationError("Tahmin kimliği/model sürümü boş olamaz.")
        if not 0 <= self.data_quality_score <= 100:
            raise DataValidationError("Kalite puanı 0-100 aralığında olmalıdır.")
        for name, value in (("expected_home", self.expected_home), ("expected_away", self.expected_away)):
            if isinstance(value, bool) or not math.isfinite(float(value)) or value < 0:
                raise DataValidationError(f"{name} sonlu ve negatif olmayan sayı olmalıdır.")
        if not self.probabilities:
            raise DataValidationError("Olasılık dağılımı boş olamaz.")
        for key, value in self.probabilities.items():
            if not key or isinstance(value, bool) or not math.isfinite(float(value)) or not 0 <= value <= 1:
                raise DataValidationError(f"{key} olasılığı geçersiz.")


def validate_model_inputs(fixture: Fixture, quality: DataQuality, sport: str) -> None:
    if not isinstance(fixture, Fixture):
        raise DataValidationError("Model için doğrulanmış Fixture gerekli.")
    if fixture.sport != sport:
        raise DataValidationError(f"{sport} modeli {fixture.sport} fikstürünü kabul etmez.")
    if not isinstance(quality, DataQuality):
        raise DataValidationError("Model için DataQuality nesnesi gerekli.")
    if not quality.eligible or quality.score < DEFAULT_MIN_DATA_QUALITY:
        raise DataValidationError(
            f"Veri kalitesi {DEFAULT_MIN_DATA_QUALITY}/100 altında veya uygun değil; tahmin üretilmedi."
        )


def finite_nonnegative(value: float, field_name: str) -> float:
    if isinstance(value, bool):
        raise DataValidationError(f"{field_name} sayısal olmalıdır.")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DataValidationError(f"{field_name} sayısal olmalıdır.") from exc
    if not math.isfinite(number) or number < 0:
        raise DataValidationError(f"{field_name} sonlu ve negatif olmayan sayı olmalıdır.")
    return number


def require_sample(matches: int, label: str, minimum: int = 3) -> None:
    if isinstance(matches, bool) or not isinstance(matches, int) or matches < minimum:
        raise DataValidationError(f"{label} için en az {minimum} geçerli geçmiş maç gerekli.")
