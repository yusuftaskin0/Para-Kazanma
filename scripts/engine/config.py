"""Validated, environment-driven configuration for V8.0."""

from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path

from .errors import ConfigurationError

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
REPORTS_DIR = PROJECT_ROOT / "reports"
DATA_DIR = PROJECT_ROOT / "data"
PREDICTIONS_FILE = DATA_DIR / "predictions.jsonl"
IDDAA_ODDS_FILE = DATA_DIR / "iddaa_odds.json"
SETTLEMENTS_FILE = DATA_DIR / "settlements.jsonl"
IDDAA_EVENT_LINKS_FILE = DATA_DIR / "iddaa_event_links.jsonl"
MODEL_STATE_FILE = DATA_DIR / "model_state.json"
PERFORMANCE_HISTORY_FILE = DATA_DIR / "performance_history.jsonl"

DEFAULT_MIN_DATA_QUALITY = 75
DEFAULT_MIN_PICK_PROBABILITY = 0.70
DEFAULT_MONTE_CARLO_RUNS = 500_000
DEFAULT_STRESS_RUNS = 250_000
DEFAULT_BOOTSTRAP_RUNS = 50_000
DEFAULT_SCREENING_MONTE_CARLO_RUNS = 50_000
DEFAULT_SCREENING_STRESS_RUNS = 25_000
DEFAULT_SCREENING_BOOTSTRAP_RUNS = 5_000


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


def _bounded_int(name: str, default: int, *, minimum: int, maximum: int) -> int:
    value = _positive_int(name, default, minimum=minimum)
    if value > maximum:
        raise ConfigurationError(f"{name} en fazla {maximum} olmalıdır.")
    return value


@dataclass(frozen=True, slots=True)
class EngineConfig:
    """Immutable settings; secrets are read but never logged."""

    min_data_quality: int = DEFAULT_MIN_DATA_QUALITY
    monte_carlo_runs: int = DEFAULT_MONTE_CARLO_RUNS
    stress_runs: int = DEFAULT_STRESS_RUNS
    bootstrap_runs: int = DEFAULT_BOOTSTRAP_RUNS
    screening_monte_carlo_runs: int = DEFAULT_SCREENING_MONTE_CARLO_RUNS
    screening_stress_runs: int = DEFAULT_SCREENING_STRESS_RUNS
    screening_bootstrap_runs: int = DEFAULT_SCREENING_BOOTSTRAP_RUNS
    api_timeout_seconds: int = 20
    random_seed: int = 731
    allow_unverified_fixtures: bool = False
    gemini_api_key: str | None = None
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    min_pick_probability: float = DEFAULT_MIN_PICK_PROBABILITY
    dino_api_key: str | None = None
    dino_league_map_json: str | None = None
    dino_max_odds_events_per_run: int = 60
    dino_max_league_queries: int = 20
    dino_iddaa_parity_verified: bool = False
    iddaa_com_league_map_json: str | None = None
    iddaa_com_team_map_json: str | None = None
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_research_enabled: bool = True
    gemini_research_batch_size: int = 8
    gemini_research_max_requests: int = 100
    gemini_research_cache_hours: int = 6
    gemini_research_timeout_seconds: int = 12

    @classmethod
    def from_env(cls) -> "EngineConfig":
        quality = _positive_int("ENGINE_MIN_DATA_QUALITY", DEFAULT_MIN_DATA_QUALITY, minimum=DEFAULT_MIN_DATA_QUALITY)
        if quality > 100:
            raise ConfigurationError("ENGINE_MIN_DATA_QUALITY 100 değerini aşamaz.")

        timeout = _positive_int("ENGINE_API_TIMEOUT_SECONDS", 20)
        seed = _positive_int("ENGINE_RANDOM_SEED", 731, minimum=0)
        raw_pick_probability = os.getenv(
            "ENGINE_MIN_PICK_PROBABILITY", str(DEFAULT_MIN_PICK_PROBABILITY)
        )
        try:
            min_pick_probability = float(raw_pick_probability)
        except (TypeError, ValueError) as exc:
            raise ConfigurationError("ENGINE_MIN_PICK_PROBABILITY sayısal olmalıdır.") from exc
        if not math.isfinite(min_pick_probability) or not DEFAULT_MIN_PICK_PROBABILITY <= min_pick_probability <= 1.0:
            raise ConfigurationError("ENGINE_MIN_PICK_PROBABILITY 0.70-1.00 arasında olmalıdır.")

        raw_dino_parity = os.getenv(
            "IDDAA_DINO_PARITY_VERIFIED", "false"
        ).strip().casefold()
        if raw_dino_parity not in {"true", "false", "1", "0", "yes", "no"}:
            raise ConfigurationError(
                "IDDAA_DINO_PARITY_VERIFIED true/false biçiminde olmalıdır."
            )
        dino_parity_verified = raw_dino_parity in {"true", "1", "yes"}

        raw_research_enabled = os.getenv("GEMINI_RESEARCH_ENABLED", "true").strip().casefold()
        if raw_research_enabled not in {"true", "false", "1", "0", "yes", "no"}:
            raise ConfigurationError("GEMINI_RESEARCH_ENABLED true/false biçiminde olmalıdır.")
        research_enabled = raw_research_enabled in {"true", "1", "yes"}
        gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
        if not gemini_model or len(gemini_model) > 100 or "/" in gemini_model:
            raise ConfigurationError("GEMINI_MODEL güvenli model adı biçiminde olmalıdır.")

        return cls(
            min_data_quality=quality,
            monte_carlo_runs=_positive_int("ENGINE_MONTE_CARLO_RUNS", DEFAULT_MONTE_CARLO_RUNS),
            stress_runs=_positive_int("ENGINE_STRESS_RUNS", DEFAULT_STRESS_RUNS),
            bootstrap_runs=_positive_int("ENGINE_BOOTSTRAP_RUNS", DEFAULT_BOOTSTRAP_RUNS),
            screening_monte_carlo_runs=_bounded_int(
                "ENGINE_SCREENING_MONTE_CARLO_RUNS",
                DEFAULT_SCREENING_MONTE_CARLO_RUNS,
                minimum=1,
                maximum=DEFAULT_MONTE_CARLO_RUNS,
            ),
            screening_stress_runs=_bounded_int(
                "ENGINE_SCREENING_STRESS_RUNS",
                DEFAULT_SCREENING_STRESS_RUNS,
                minimum=1,
                maximum=DEFAULT_STRESS_RUNS,
            ),
            screening_bootstrap_runs=_bounded_int(
                "ENGINE_SCREENING_BOOTSTRAP_RUNS",
                DEFAULT_SCREENING_BOOTSTRAP_RUNS,
                minimum=1,
                maximum=DEFAULT_BOOTSTRAP_RUNS,
            ),
            api_timeout_seconds=timeout,
            random_seed=seed,
            # Production default remains fail-closed. This flag is reserved
            # for explicitly isolated tests, never for live prediction runs.
            allow_unverified_fixtures=False,
            gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN") or None,
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID") or None,
            min_pick_probability=min_pick_probability,
            dino_api_key=os.getenv("DINO_API_KEY") or None,
            dino_league_map_json=os.getenv("DINO_LEAGUE_MAP_JSON") or None,
            dino_max_odds_events_per_run=_bounded_int(
                "DINO_MAX_ODDS_EVENTS_PER_RUN", 60, minimum=1, maximum=1000
            ),
            dino_max_league_queries=_bounded_int(
                "DINO_MAX_LEAGUE_QUERIES", 20, minimum=1, maximum=100
            ),
            dino_iddaa_parity_verified=dino_parity_verified,
            iddaa_com_league_map_json=os.getenv("IDDAA_COM_LEAGUE_MAP_JSON") or None,
            iddaa_com_team_map_json=os.getenv("IDDAA_COM_TEAM_MAP_JSON") or None,
            gemini_model=gemini_model,
            gemini_research_enabled=research_enabled,
            gemini_research_batch_size=_bounded_int(
                "GEMINI_RESEARCH_BATCH_SIZE", 8, minimum=1, maximum=20
            ),
            gemini_research_max_requests=_bounded_int(
                "GEMINI_RESEARCH_MAX_REQUESTS", 100, minimum=1, maximum=200
            ),
            gemini_research_cache_hours=_bounded_int(
                "GEMINI_RESEARCH_CACHE_HOURS", 6, minimum=1, maximum=72
            ),
            gemini_research_timeout_seconds=_bounded_int(
                "GEMINI_RESEARCH_TIMEOUT_SECONDS", 12, minimum=1, maximum=60
            ),
        )


def ensure_runtime_directories() -> None:
    """Create only engine-owned runtime directories."""
    try:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ConfigurationError("Motor çalışma klasörleri oluşturulamadı.") from exc
