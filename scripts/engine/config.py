"""Validated, environment-driven configuration for V8.0."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from .errors import ConfigurationError

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
REPORTS_DIR = PROJECT_ROOT / "reports"
DATA_DIR = PROJECT_ROOT / "data"
PREDICTIONS_FILE = DATA_DIR / "predictions.jsonl"
SETTLEMENTS_FILE = DATA_DIR / "settlements.jsonl"
MODEL_STATE_FILE = DATA_DIR / "model_state.json"
PERFORMANCE_HISTORY_FILE = DATA_DIR / "performance_history.jsonl"

DEFAULT_MIN_DATA_QUALITY = 80
DEFAULT_MONTE_CARLO_RUNS = 500_000
DEFAULT_STRESS_RUNS = 250_000
DEFAULT_BOOTSTRAP_RUNS = 50_000


def _positive_int(name: str, default: int, *, minimum: int = 1) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        value = int(raw)
    except (TypeError, ValueError) as exc:
        raise ConfigurationError(f"{name} tam sayı olmalıdır.") from exc
    if value < minimum:
        raise ConfigurationError(f"{name} en az {minimum} olmalıdır.")
    return value


@dataclass(frozen=True, slots=True)
class EngineConfig:
    """Immutable settings; secrets are read but never logged."""

    min_data_quality: int = DEFAULT_MIN_DATA_QUALITY
    monte_carlo_runs: int = DEFAULT_MONTE_CARLO_RUNS
    stress_runs: int = DEFAULT_STRESS_RUNS
    bootstrap_runs: int = DEFAULT_BOOTSTRAP_RUNS
    api_timeout_seconds: int = 20
    random_seed: int = 731
    allow_unverified_fixtures: bool = False
    gemini_api_key: str | None = None
    openrouter_api_key: str | None = None
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None

    @classmethod
    def from_env(cls) -> "EngineConfig":
        quality = _positive_int("ENGINE_MIN_DATA_QUALITY", DEFAULT_MIN_DATA_QUALITY, minimum=DEFAULT_MIN_DATA_QUALITY)
        if quality > 100:
            raise ConfigurationError("ENGINE_MIN_DATA_QUALITY 100 değerini aşamaz.")

        timeout = _positive_int("ENGINE_API_TIMEOUT_SECONDS", 20)
        seed = _positive_int("ENGINE_RANDOM_SEED", 731, minimum=0)

        return cls(
            min_data_quality=quality,
            monte_carlo_runs=_positive_int("ENGINE_MONTE_CARLO_RUNS", DEFAULT_MONTE_CARLO_RUNS),
            stress_runs=_positive_int("ENGINE_STRESS_RUNS", DEFAULT_STRESS_RUNS),
            bootstrap_runs=_positive_int("ENGINE_BOOTSTRAP_RUNS", DEFAULT_BOOTSTRAP_RUNS),
            api_timeout_seconds=timeout,
            random_seed=seed,
            # Production default remains fail-closed. This flag is reserved
            # for explicitly isolated tests, never for live prediction runs.
            allow_unverified_fixtures=False,
            gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
            openrouter_api_key=os.getenv("OPENROUTER_API_KEY") or None,
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN") or None,
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID") or None,
        )


def ensure_runtime_directories() -> None:
    """Create only engine-owned runtime directories."""
    try:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ConfigurationError("Motor çalışma klasörleri oluşturulamadı.") from exc
