""""Typed domain records shared across V8.0 modules."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True, slots=True)
class Fixture:
    sport: str
    home_name: str
    away_name: str
    competition: str
    kickoff: datetime
    provider: str
    provider_match_id: str
    source_payload: dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    def __post_init__(self) -> None:
        sport = self.sport.strip().lower()
        if sport not in {"football", "basketball"}:
            raise ValueError("sport football veya basketball olmalıdır.")
        for name, value in (
            ("home_name", self.home_name),
            ("away_name", self.away_name),
            ("competition", self.competition),
            ("provider", self.provider),
            ("provider_match_id", self.provider_match_id),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} boş olamaz.")
        if self.kickoff.tzinfo is None or self.kickoff.utcoffset() is None:
            raise ValueError("kickoff saat dilimi içermelidir.")
        object.__setattr__(self, "sport", sport)
        object.__setattr__(self, "provider_match_id", self.provider_match_id.strip())

    @property
    def identity(self) -> str:
        return f"{self.provider.strip().lower()}:{self.sport}:{self.provider_match_id}"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["kickoff"] = self.kickoff.astimezone(timezone.utc).isoformat()
        data.pop("source_payload", None)
        data["identity"] = self.identity
        return data


@dataclass(frozen=True, slots=True)
class DataQuality:
    score: int
    eligible: bool
    notes: tuple[str, ...] = ()
    breakdown: dict[str, int | str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if isinstance(self.score, bool) or not isinstance(self.score, int) or not 0 <= self.score <= 100:
            raise ValueError("DataQuality.score 0-100 arasında tam sayı olmalıdır.")
        if self.eligible and self.score < 80:
            raise ValueError("80 altındaki kalite puanı uygun kabul edilemez.")


@dataclass(frozen=True, slots=True)
class PredictionRecord:
    prediction_id: str
    fixture_identity: str
    engine_version: str
    recorded_at: datetime
    kickoff: datetime
    status: str = "PENDING"
    probabilities: dict[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.prediction_id.strip() or not self.fixture_identity.strip():
            raise ValueError("Tahmin ve fikstür kimliği boş olamaz.")
        if self.status not in {"PENDING", "SETTLED", "VOID", "REVIEW"}:
            raise ValueError("Geçersiz tahmin durumu.")
        for timestamp in (self.recorded_at, self.kickoff):
            if timestamp.tzinfo is None or timestamp.utcoffset() is None:
                raise ValueError("Tahmin tarihleri saat dilimi içermelidir.")
        for key, value in self.probabilities.items():
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0.0 <= float(value) <= 1.0:
                raise ValueError(f"{key} olasılığı 0-1 aralığında olmalıdır.")
