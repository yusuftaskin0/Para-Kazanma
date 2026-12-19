from advanced_models import run_advanced_models

import hashlib
import json
import logging
import math
import os
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

import numpy as np
import requests

from sportscore_client import SportScoreClient


# ============================================================
# QUANTITATIVE RISK ENGINE V7.3
# Complete replacement: scripts/run_analysis.py
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
REPORTS_DIR = ROOT / "reports"

MEMORY_FILE = ROOT / "memory.json"
PREDICTIONS_FILE = ROOT / "predictions.jsonl"
PROMPT_FILE = SCRIPTS_DIR / "prompt.md"

ENGINE_VERSION = "7.3"

MONTE_CARLO_RUNS = 500_000
STRESS_RUNS = 250_000
BOOTSTRAP_RUNS = 50_000

MIN_DATA_QUALITY = 80
MAX_HISTORY_AGE_DAYS = 365
TEAM_HISTORY_LIMIT = 30

FIXTURE_LOOKAHEAD_DAYS = max(
    1, min(14, int(os.getenv("FIXTURE_LOOKAHEAD_DAYS", "7")))
)

REQUEST_TIMEOUT = 35
MAX_TELEGRAM_LENGTH = 3900
AI_MAX_MATCHES_PER_SPORT = 12

RANDOM_SEED = int(os.getenv("ENGINE_RANDOM_SEED", "731"))
rng = np.random.default_rng(RANDOM_SEED)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

# Önceki gemini-2.5-flash modeli için 404 alındı.
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL", "gemini-3.5-flash-lite"
).strip()

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL", "openrouter/free"
).strip()

HTTP = requests.Session()
HTTP.headers.update({
    "User-Agent": "QuantitativeRiskEngine/7.3",
    "Accept": "application/json",
})

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s UTC | %(levelname)s | %(message)s",
)


# ============================================================
# GENERAL HELPERS
# ============================================================

def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso() -> str:
    return utc_now().isoformat()


def log(message: Any) -> None:
    value = str(message)

    for secret in (
        GEMINI_API_KEY,
        OPENROUTER_API_KEY,
        TELEGRAM_BOT_TOKEN,
    ):
        if secret:
            value = value.replace(secret, "[REDACTED]")

    value = re.sub(
        r"Bearer\s+\S+",
        "Bearer [REDACTED]",
        value,
        flags=re.IGNORECASE,
    )

    logging.info(value[:2000])


def safe_float(value: Any) -> Optional[float]:
    try:
        if value is None:
            return None

        result = float(value)

        return result if math.isfinite(result) else None

    except (TypeError, ValueError, OverflowError):
        return None


def safe_int(value: Any) -> Optional[int]:
    number = safe_float(value)

    if number is None or not number.is_integer():
        return None

    return int(number)


def safe_text(
    value: Any,
    default: str = "Bilinmiyor",
) -> str:

    if value is None:
        return default

    if isinstance(value, dict):
        for key in (
            "name",
            "team_name",
            "title",
            "display_name",
            "short_name",
            "label",
        ):
            if value.get(key) is not None:
                return str(value[key]).strip()

        return default

    result = str(value).strip()

    return result or default


def normalize_name(value: Any) -> str:
    text = safe_text(value, "").lower()

    replacements = {
        "ı": "i",
        "ğ": "g",
        "ü": "u",
        "ş": "s",
        "ö": "o",
        "ç": "c",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = re.sub(r"[^a-z0-9\s-]", "", text)

    return re.sub(r"\s+", " ", text).strip()


def parse_datetime(value: Any) -> Optional[datetime]:
    if value is None:
        return None

    try:
        if isinstance(value, (int, float)):
            timestamp = float(value)

            if timestamp > 10_000_000_000:
                timestamp /= 1000

            return datetime.fromtimestamp(
                timestamp,
                tz=timezone.utc,
            )

        text = str(value).strip()

        if not text:
            return None

        if text.endswith("Z"):
            text = text[:-1] + "+00:00"

        result = datetime.fromisoformat(text)

        if result.tzinfo is None:
            result = result.replace(tzinfo=timezone.utc)

        return result.astimezone(timezone.utc)

    except (ValueError, TypeError, OverflowError, OSError):
        return None


def atomic_json_save(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_suffix(path.suffix + ".tmp")

    with temporary.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2,
        )

    temporary.replace(path)


def safe_json_load(path: Path, default: Any) -> Any:
    if not path.exists():
        return default

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except (OSError, json.JSONDecodeError):
        return default


def append_jsonl(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("a", encoding="utf-8") as file:
        file.write(
            json.dumps(data, ensure_ascii=False) + "\n"
        )


def load_prompt() -> str:
    try:
        return PROMPT_FILE.read_text(encoding="utf-8")

    except OSError:
        return (
            "Verileri dikkatli yorumla. Eksik veri uydurma. "
            "Python hesaplamalarını değiştirme. "
            "Veri kalitesi 80 altındaki maçları destekleme. "
            "Kesin kazanç garantisi verme."
        )


# ============================================================
# MATCH NORMALIZATION
# ============================================================

HOME_KEYS = (
    "home",
    "home_team",
    "homeTeam",
    "home_participant",
    "homeParticipant",
)

AWAY_KEYS = (
    "away",
    "away_team",
    "awayTeam",
    "away_participant",
    "awayParticipant",
)


def side_object(match: dict, side: str) -> Any:
    keys = HOME_KEYS if side == "home" else AWAY_KEYS

    for key in keys:
        if match.get(key) is not None:
            return match[key]

    return None


def team_name(match: dict, side: str) -> str:
    obj = side_object(match, side)

    if obj is not None:
        name = safe_text(obj, "")

        if name:
            return name

    for key in (f"{side}_name", f"{side}Name"):
        if match.get(key):
            return safe_text(match[key])

    return "Bilinmiyor"


def team_slug(match: dict, side: str) -> Optional[str]:
    for key in (f"{side}_slug", f"{side}Slug"):
        value = match.get(key)

        if isinstance(value, str) and value.strip():
            return value.strip()

    obj = side_object(match, side)

    if isinstance(obj, dict):
        for key in ("slug", "team_slug", "teamSlug"):
            value = obj.get(key)

            if isinstance(value, str) and value.strip():
                return value.strip()

    return None


def team_id(match: dict, side: str) -> Optional[str]:
    obj = side_object(match, side)

    if isinstance(obj, dict):
        for key in ("id", "team_id", "teamId"):
            if obj.get(key) is not None:
                return str(obj[key])

    return None


def score_value(match: dict, side: str) -> Optional[int]:
    for key in (
        f"{side}_score",
        f"score_{side}",
        f"{side}Score",
    ):
        if key in match:
            value = safe_int(match.get(key))

            if value is not None:
                return value

    obj = side_object(match, side)

    if isinstance(obj, dict):
        for key in ("score", "goals", "points"):
            value = safe_int(obj.get(key))

            if value is not None:
                return value

    scores = match.get("scores")

    if isinstance(scores, dict):
        for key in (side, f"{side}_score"):
            value = safe_int(scores.get(key))

            if value is not None:
                return value

    return None


def match_status(match: dict) -> str:
    value = (
        match.get("status")
        or match.get("status_text")
        or match.get("state")
        or ""
    )

    if isinstance(value, dict):
        value = (
            value.get("name")
            or value.get("label")
            or value.get("short")
            or value.get("type")
            or ""
        )

    return str(value).strip().lower()


FINISHED_STATUSES = {
    "finished",
    "ended",
    "complete",
    "completed",
    "ft",
    "aet",
    "final",
    "after overtime",
    "after penalties",
}

LIVE_STATUSES = {
    "live",
    "in progress",
    "in_progress",
    "playing",
    "1h",
    "2h",
    "ht",
    "q1",
    "q2",
    "q3",
    "q4",
    "ot",
    "halftime",
}


def is_finished(match: dict) -> bool:
    return match_status(match) in FINISHED_STATUSES


def is_live(match: dict) -> bool:
    return match_status(match) in LIVE_STATUSES


def kickoff_time(match: dict) -> Optional[datetime]:
    for key in (
        "time",
        "date",
        "start_time",
        "startTime",
        "kickoff",
        "kickoff_time",
        "scheduled_at",
    ):
        result = parse_datetime(match.get(key))

        if result is not None:
            return result

    return None


def competition_name(match: dict) -> str:
    for key in (
        "competition",
        "league",
        "tournament",
        "competition_name",
    ):
        if match.get(key):
            return safe_text(match[key])

    return "Bilinmiyor"


def real_match_id(match: dict) -> Optional[str]:
    # SportScore bazı maç kayıtlarında kimliği "pk" alanında döndürüyor.
    for key in (
        "id",
        "match_id",
        "matchId",
        "fixture_id",
        "pk",
    ):
        value = match.get(key)

        if value is not None and str(value).strip():
            return str(value).strip()

    return None


def extract_match_nodes(payload: Any) -> list[dict]:
    results = []
    visited = set()

    def walk(node: Any) -> None:
        if isinstance(node, list):
            for item in node:
                walk(item)

            return

        if not isinstance(node, dict):
            return

        identity = id(node)

        if identity in visited:
            return

        visited.add(identity)

        if (
            side_object(node, "home") is not None
            and side_object(node, "away") is not None
            and team_name(node, "home") != "Bilinmiyor"
            and team_name(node, "away") != "Bilinmiyor"
        ):
            results.append(node)

        for value in node.values():
            if isinstance(value, (dict, list)):
                walk(value)

    walk(payload)

    return results


def fixture_key(match: dict) -> str:
    identifier = real_match_id(match)

    if identifier:
        return "id:" + identifier

    raw = "|".join([
        competition_name(match),
        normalize_name(team_name(match, "home")),
        normalize_name(team_name(match, "away")),
        str(kickoff_time(match) or ""),
    ])

    return "hash:" + hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()[:32]


def prepare_fixture(match: dict, sport: str) -> dict:
    return {
        "id": fixture_key(match),
        "real_id": real_match_id(match),
        "sport": sport,
        "home_name": team_name(match, "home"),
        "away_name": team_name(match, "away"),
        "home_slug": team_slug(match, "home"),
        "away_slug": team_slug(match, "away"),
        "home_team_id": team_id(match, "home"),
        "away_team_id": team_id(match, "away"),
        "competition": competition_name(match),
        "kickoff": kickoff_time(match),
        "status": match_status(match),
        "url": match.get("url"),
    }


# ============================================================
# FIXTURE DISCOVERY
# ============================================================

def discover_upcoming_fixtures(
    client: SportScoreClient,
    sport: str,
    cache: dict,
) -> tuple[list[dict], int, int]:

    start_date = utc_now().date()

    end_date = start_date + timedelta(
        days=FIXTURE_LOOKAHEAD_DAYS
    )

    log(
        f"{sport.upper()}: tarih bazlı fikstür taraması "
        f"{start_date} - {end_date}"
    )

    raw_matches = client.get_fixtures_range(
        sport=sport,
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
        status="upcoming",
        limit_per_day=100,
    )

    now = utc_now()
    fixtures = {}
    discovered_teams = set()

    for raw_match in raw_matches:
        if not isinstance(raw_match, dict):
            continue

        nodes = extract_match_nodes(raw_match)

        if (
            not nodes
            and side_object(raw_match, "home") is not None
            and side_object(raw_match, "away") is not None
        ):
            nodes = [raw_match]

        for match in nodes:
            kickoff = kickoff_time(match)

            if kickoff is None or kickoff <= now:
                continue

            if is_finished(match) or is_live(match):
                continue

            fixture = prepare_fixture(match, sport)

            if (
                fixture["home_name"] == "Bilinmiyor"
                or fixture["away_name"] == "Bilinmiyor"
            ):
                continue

            for side in ("home", "away"):
                slug = fixture.get(f"{side}_slug")

                if slug:
                    discovered_teams.add(slug)

            fixtures[fixture["id"]] = {
                "raw": match,
                "fixture": fixture,
            }

    results = list(fixtures.values())

    results.sort(
        key=lambda item: (
            item["fixture"]["kickoff"]
            or datetime.max.replace(tzinfo=timezone.utc)
        )
    )

    log(
        f"{sport.upper()}: API kayıtları={len(raw_matches)}, "
        f"yaklaşan maç={len(results)}, "
        f"takım={len(discovered_teams)}"
    )

    return results, len(raw_matches), len(discovered_teams)


def get_team_schedule(
    client: SportScoreClient,
    sport: str,
    slug: Optional[str],
    cache: dict,
) -> Any:

    if not slug:
        return None

    key = (sport, slug)

    if key in cache:
        return cache[key]

    try:
        response = client.get_team_matches(
            sport=sport,
            slug=slug,
            limit=TEAM_HISTORY_LIMIT,
        )

        cache[key] = response

        return response

    except Exception as exc:
        log(
            f"Takım geçmişi alınamadı ({slug}): "
            f"{type(exc).__name__}"
        )

        cache[key] = None

        return None


# ============================================================
# TEAM HISTORY
# ============================================================

def parse_team_history(
    response: Any,
    target_name: str,
    target_slug: Optional[str],
    target_id: Optional[str],
) -> list[dict]:

    records = []

    normalized_name = normalize_name(target_name)
    normalized_slug = normalize_name(target_slug or "")
    normalized_id = str(target_id or "")

    cutoff = utc_now().timestamp() - (
        MAX_HISTORY_AGE_DAYS * 86400
    )

    for match in extract_match_nodes(response):
        if not is_finished(match):
            continue

        home_score = score_value(match, "home")
        away_score = score_value(match, "away")

        if home_score is None or away_score is None:
            continue

        if home_score < 0 or away_score < 0:
            continue

        home_name = normalize_name(team_name(match, "home"))
        away_name = normalize_name(team_name(match, "away"))

        home_slug = normalize_name(
            team_slug(match, "home") or ""
        )

        away_slug = normalize_name(
            team_slug(match, "away") or ""
        )

        home_id = str(team_id(match, "home") or "")
        away_id = str(team_id(match, "away") or "")

        home_match = (
            (
                bool(normalized_name)
                and home_name == normalized_name
            )
            or (
                bool(normalized_slug)
                and home_slug == normalized_slug
            )
            or (
                bool(normalized_id)
                and home_id == normalized_id
            )
        )

        away_match = (
            (
                bool(normalized_name)
                and away_name == normalized_name
            )
            or (
                bool(normalized_slug)
                and away_slug == normalized_slug
            )
            or (
                bool(normalized_id)
                and away_id == normalized_id
            )
        )

        if home_match == away_match:
            continue

        date = kickoff_time(match)

        if date is None or date.timestamp() < cutoff:
            continue

        if home_match:
            scored, conceded = home_score, away_score
        else:
            scored, conceded = away_score, home_score

        records.append({
            "scored": scored,
            "conceded": conceded,
            "date": date,
            "match_id": real_match_id(match),
        })

    unique = {}

    for item in records:
        key = item["match_id"] or (
            item["scored"],
            item["conceded"],
            item["date"].isoformat(),
        )

        unique[key] = item

    result = list(unique.values())

    result.sort(
        key=lambda item: item["date"],
        reverse=True,
    )

    return result[:20]


def fetch_team_history(
    client: SportScoreClient,
    sport: str,
    name: str,
    slug: Optional[str],
    identifier: Optional[str],
    cache: dict,
) -> list[dict]:

    response = get_team_schedule(
        client,
        sport,
        slug,
        cache,
    )

    if response is None:
        return []

    return parse_team_history(
        response,
        name,
        slug,
        identifier,
    )


def weighted_mean(values: list[float]) -> Optional[float]:
    if not values:
        return None

    array = np.asarray(values, dtype=float)

    weights = np.power(
        0.90,
        np.arange(array.size),
    )

    return float(np.average(array, weights=weights))


def summarize_history(history: list[dict]) -> dict:
    scored = [
        float(item["scored"])
        for item in history
    ]

    conceded = [
        float(item["conceded"])
        for item in history
    ]

    dates = [
        item["date"]
        for item in history
        if item.get("date")
    ]

    return {
        "matches": len(history),
        "scored": scored,
        "conceded": conceded,
        "scored_mean": weighted_mean(scored),
        "conceded_mean": weighted_mean(conceded),
        "scored_std": (
            float(np.std(scored, ddof=1))
            if len(scored) >= 2 else None
        ),
        "conceded_std": (
            float(np.std(conceded, ddof=1))
            if len(conceded) >= 2 else None
        ),
        "latest_date": max(dates) if dates else None,
    }


# ============================================================
# DATA QUALITY
# ============================================================

def calculate_data_quality(
    fixture: dict,
    home: dict,
    away: dict,
) -> tuple[int, list[str], dict]:

    score = 0
    notes = []
    breakdown = {}

    fixture_score = 0

    if fixture.get("real_id"):
        fixture_score += 8
    else:
        notes.append("Gerçek maç kimliği eksik.")

    if fixture.get("kickoff"):
        fixture_score += 7
    else:
        notes.append("Başlangıç zamanı eksik.")

    if fixture.get("status"):
        fixture_score += 5
    else:
        notes.append("Maç durumu eksik.")

    if (
        fixture.get("home_name") != "Bilinmiyor"
        and fixture.get("away_name") != "Bilinmiyor"
    ):
        fixture_score += 5
    else:
        notes.append("Takım bilgileri eksik.")

    breakdown["fixture_integrity"] = fixture_score
    score += fixture_score

    history_score = 0

    for label, stats in (
        ("Ev sahibi", home),
        ("Deplasman", away),
    ):
        count = stats["matches"]

        if count >= 8:
            history_score += 15

        elif count >= 5:
            history_score += 11

        elif count >= 3:
            history_score += 6

        else:
            notes.append(
                f"{label} geçmiş maç örneği yetersiz: {count}."
            )

    breakdown["history_sample"] = history_score
    score += history_score

    freshness_score = 0
    now = utc_now()

    for label, stats in (
        ("Ev sahibi", home),
        ("Deplasman", away),
    ):
        latest = stats.get("latest_date")

        if latest is None:
            notes.append(
                f"{label} geçmiş maç tarihi bulunamadı."
            )
            continue

        age = (now - latest).days

        if 0 <= age <= 60:
            freshness_score += 7

        elif 61 <= age <= 120:
            freshness_score += 4

        else:
            notes.append(
                f"{label} geçmiş verisi eski: {age} gün."
            )

    breakdown["freshness"] = freshness_score
    score += freshness_score

    statistics_score = 0

    for label, stats in (
        ("Ev sahibi", home),
        ("Deplasman", away),
    ):
        if (
            stats["scored_mean"] is not None
            and stats["conceded_mean"] is not None
        ):
            statistics_score += 5

        else:
            notes.append(
                f"{label} ortalamaları eksik."
            )

        if (
            stats["scored_std"] is not None
            and stats["conceded_std"] is not None
        ):
            statistics_score += 5

        else:
            notes.append(
                f"{label} standart sapmaları eksik."
            )

    breakdown["statistical_integrity"] = statistics_score
    score += statistics_score

    breakdown["independent_verification"] = 0

    notes.append(
        "Bağımsız ikinci veri kaynağı bulunmadığından "
        "doğrulama puanı verilmedi."
    )

    # Kritik güvenlik kapısı:
    # Gerçek maç kimliği olmayan fikstür 80 puana ulaşamaz.
    if not fixture.get("real_id"):
        score = min(score, MIN_DATA_QUALITY - 1)

        notes.append(
            "Gerçek maç kimliği eksik: tahmin güvenlik kapısı kapalı."
        )

        breakdown["critical_identity_gate"] = "BLOCKED"

    else:
        breakdown["critical_identity_gate"] = "PASSED"

    return min(int(score), 100), notes, breakdown


# ============================================================
# FOOTBALL MODEL
# ============================================================

def football_expected_goals(
    home: dict,
    away: dict,
) -> tuple[float, float]:

    values = (
        home["scored_mean"],
        home["conceded_mean"],
        away["scored_mean"],
        away["conceded_mean"],
    )

    if any(value is None for value in values):
        raise ValueError(
            "Futbol istatistikleri eksik."
        )

    home_lambda = math.sqrt(
        max(0.05, home["scored_mean"])
        * max(0.05, away["conceded_mean"])
    ) * 1.08

    away_lambda = math.sqrt(
        max(0.05, away["scored_mean"])
        * max(0.05, home["conceded_mean"])
    ) / 1.08

    return (
        float(np.clip(home_lambda, 0.10, 5.0)),
        float(np.clip(away_lambda, 0.10, 5.0)),
    )



def football_monte_carlo(
    home_lambda: float,
    away_lambda: float,
) -> dict:
    """Futbol Monte Carlo simülasyonunu çalıştırır."""

    home = rng.poisson(
        home_lambda,
        MONTE_CARLO_RUNS,
    )

    away = rng.poisson(
        away_lambda,
        MONTE_CARLO_RUNS,
    )

    if len(home) != len(away):
        raise ValueError(
            "Monte Carlo ev ve deplasman örnek sayıları eşleşmiyor."
        )

    if len(home) == 0:
        raise ValueError(
            "Monte Carlo simülasyonu boş sonuç üretti."
        )

    total = home + away

    return {
        "runs": int(len(home)),
        "home_win": float(np.mean(home > away)),
        "draw": float(np.mean(home == away)),
        "away_win": float(np.mean(home < away)),
        "btts": float(
            np.mean((home > 0) & (away > 0))
        ),
        "over_15": float(np.mean(total >= 2)),
        "over_25": float(np.mean(total >= 3)),
        "over_35": float(np.mean(total >= 4)),
        "under_25": float(np.mean(total <= 2)),
        "expected_total": float(np.mean(total)),
        "home_goals_mean": float(np.mean(home)),
        "away_goals_mean": float(np.mean(away)),
    }



def football_stress_test(
    home_lambda: float,
    away_lambda: float,
) -> dict:
    """Futbol stres testini çalıştırır."""

    home_factor = rng.uniform(
        0.85,
        1.15,
        STRESS_RUNS,
    )

    away_factor = rng.uniform(
        0.85,
        1.15,
        STRESS_RUNS,
    )

    home = rng.poisson(
        np.maximum(
            0.05,
            home_lambda * home_factor,
        )
    )

    away = rng.poisson(
        np.maximum(
            0.05,
            away_lambda * away_factor,
        )
    )

    if len(home) != len(away):
        raise ValueError(
            "Stres testi ev ve deplasman örnek sayıları eşleşmiyor."
        )

    if len(home) == 0:
        raise ValueError(
            "Stres testi boş sonuç üretti."
        )

    return {
        "runs": int(len(home)),
        "home_win": float(np.mean(home > away)),
        "draw": float(np.mean(home == away)),
        "away_win": float(np.mean(home < away)),
    }
    



def football_bootstrap(
    home: dict,
    away: dict,
) -> dict:
    """Futbol bootstrap simülasyonunu çalıştırır."""

    arrays = (
        home["scored"],
        home["conceded"],
        away["scored"],
        away["conceded"],
    )

    if any(len(array) < 3 for array in arrays):
        raise ValueError(
            "Bootstrap için en az 3 gözlem gerekli."
        )

    hs, hc, aws, awc = arrays

    sampled_hs = rng.choice(
        hs,
        size=(BOOTSTRAP_RUNS, len(hs)),
        replace=True,
    ).mean(axis=1)

    sampled_hc = rng.choice(
        hc,
        size=(BOOTSTRAP_RUNS, len(hc)),
        replace=True,
    ).mean(axis=1)

    sampled_aws = rng.choice(
        aws,
        size=(BOOTSTRAP_RUNS, len(aws)),
        replace=True,
    ).mean(axis=1)

    sampled_awc = rng.choice(
        awc,
        size=(BOOTSTRAP_RUNS, len(awc)),
        replace=True,
    ).mean(axis=1)

    home_lambda = np.sqrt(
        np.maximum(0.05, sampled_hs)
        * np.maximum(0.05, sampled_awc)
    ) * 1.08

    away_lambda = np.sqrt(
        np.maximum(0.05, sampled_aws)
        * np.maximum(0.05, sampled_hc)
    ) / 1.08

    home_goals = rng.poisson(
        np.clip(home_lambda, 0.10, 5.0)
    )

    away_goals = rng.poisson(
        np.clip(away_lambda, 0.10, 5.0)
    )

    if len(home_goals) != len(away_goals):
        raise ValueError(
            "Bootstrap ev ve deplasman örnek sayıları eşleşmiyor."
        )

    if len(home_goals) == 0:
        raise ValueError(
            "Bootstrap simülasyonu boş sonuç üretti."
        )

    return {
        "runs": int(len(home_goals)),
        "home_win": float(
            np.mean(home_goals > away_goals)
        ),
        "draw": float(
            np.mean(home_goals == away_goals)
        ),
        "away_win": float(
            np.mean(home_goals < away_goals)
        ),
    }



# ============================================================
# BASKETBALL MODEL
# ============================================================

def basketball_expected_points(
    home: dict,
    away: dict,
) -> tuple[float, float]:

    values = (
        home["scored_mean"],
        home["conceded_mean"],
        away["scored_mean"],
        away["conceded_mean"],
    )

    if any(value is None for value in values):
        raise ValueError(
            "Basketbol istatistikleri eksik."
        )

    home_expected = math.sqrt(
        max(1.0, home["scored_mean"])
        * max(1.0, away["conceded_mean"])
    ) * 1.025

    away_expected = math.sqrt(
        max(1.0, away["scored_mean"])
        * max(1.0, home["conceded_mean"])
    ) / 1.025

    return (
        float(np.clip(home_expected, 40, 180)),
        float(np.clip(away_expected, 40, 180)),
    )



def basketball_monte_carlo(
    home_expected: float,
    away_expected: float,
    home_sd: float,
    away_sd: float,
) -> dict:
    """Basketbol Monte Carlo simülasyonunu çalıştırır."""

    home = np.maximum(
        0,
        np.rint(
            rng.normal(
                home_expected,
                max(5.0, home_sd),
                MONTE_CARLO_RUNS,
            )
        ),
    )

    away = np.maximum(
        0,
        np.rint(
            rng.normal(
                away_expected,
                max(5.0, away_sd),
                MONTE_CARLO_RUNS,
            )
        ),
    )

    if len(home) != len(away):
        raise ValueError(
            "Basketbol Monte Carlo örnek sayıları eşleşmiyor."
        )

    if len(home) == 0:
        raise ValueError(
            "Basketbol Monte Carlo boş sonuç üretti."
        )

    return {
        "runs": int(len(home)),
        "home_win_regulation": float(
            np.mean(home > away)
        ),
        "away_win_regulation": float(
            np.mean(away > home)
        ),
        "tie_regulation": float(
            np.mean(home == away)
        ),
        "home_score_mean": float(np.mean(home)),
        "away_score_mean": float(np.mean(away)),
        "total_mean": float(np.mean(home + away)),
    }




def basketball_stress_test(
    home_expected: float,
    away_expected: float,
    home_sd: float,
    away_sd: float,
) -> dict:
    """Basketbol stres testini çalıştırır."""

    home_factor = rng.uniform(
        0.90,
        1.10,
        STRESS_RUNS,
    )

    away_factor = rng.uniform(
        0.90,
        1.10,
        STRESS_RUNS,
    )

    home = rng.normal(
        home_expected * home_factor,
        max(5.0, home_sd),
        size=STRESS_RUNS,
    )

    away = rng.normal(
        away_expected * away_factor,
        max(5.0, away_sd),
        size=STRESS_RUNS,
    )

    if len(home) != len(away):
        raise ValueError(
            "Basketbol stres testi örnek sayıları eşleşmiyor."
        )

    if len(home) == 0:
        raise ValueError(
            "Basketbol stres testi boş sonuç üretti."
        )

    return {
        "runs": int(len(home)),
        "home_win": float(np.mean(home > away)),
        "away_win": float(np.mean(away > home)),
    }




def basketball_bootstrap(
    home: dict,
    away: dict,
) -> dict:
    """Basketbol bootstrap simülasyonunu çalıştırır."""

    arrays = (
        home["scored"],
        home["conceded"],
        away["scored"],
        away["conceded"],
    )

    if any(len(array) < 3 for array in arrays):
        raise ValueError(
            "Basketbol bootstrap için 3 gözlem gerekli."
        )

    hs, hc, aws, awc = arrays

    sampled_hs = rng.choice(
        hs,
        size=(BOOTSTRAP_RUNS, len(hs)),
        replace=True,
    ).mean(axis=1)

    sampled_hc = rng.choice(
        hc,
        size=(BOOTSTRAP_RUNS, len(hc)),
        replace=True,
    ).mean(axis=1)

    sampled_aws = rng.choice(
        aws,
        size=(BOOTSTRAP_RUNS, len(aws)),
        replace=True,
    ).mean(axis=1)

    sampled_awc = rng.choice(
        awc,
        size=(BOOTSTRAP_RUNS, len(awc)),
        replace=True,
    ).mean(axis=1)

    home_points = np.sqrt(
        np.maximum(1.0, sampled_hs)
        * np.maximum(1.0, sampled_awc)
    ) * 1.025

    away_points = np.sqrt(
        np.maximum(1.0, sampled_aws)
        * np.maximum(1.0, sampled_hc)
    ) / 1.025

    home_noise = rng.normal(
        0,
        max(5.0, float(np.std(hs, ddof=1))),
        BOOTSTRAP_RUNS,
    )

    away_noise = rng.normal(
        0,
        max(5.0, float(np.std(aws, ddof=1))),
        BOOTSTRAP_RUNS,
    )

    simulated_home = home_points + home_noise
    simulated_away = away_points + away_noise

    if len(simulated_home) != len(simulated_away):
        raise ValueError(
            "Basketbol bootstrap örnek sayıları eşleşmiyor."
        )

    if len(simulated_home) == 0:
        raise ValueError(
            "Basketbol bootstrap boş sonuç üretti."
        )

    return {
        "runs": int(len(simulated_home)),
        "home_win": float(
            np.mean(simulated_home > simulated_away)
        ),
        "away_win": float(
            np.mean(simulated_away > simulated_home)
        ),
    }



# ============================================================
# MATCH ANALYSIS
# ============================================================


def analyze_match(
    client: SportScoreClient,
    raw_match: dict,
    sport: str,
    cache: dict,
) -> dict:

    fixture = prepare_fixture(raw_match, sport)

    home_history = fetch_team_history(
        client,
        sport,
        fixture["home_name"],
        fixture["home_slug"],
        fixture["home_team_id"],
        cache,
    )

    away_history = fetch_team_history(
        client,
        sport,
        fixture["away_name"],
        fixture["away_slug"],
        fixture["away_team_id"],
        cache,
    )

    home = summarize_history(home_history)
    away = summarize_history(away_history)

    quality, notes, breakdown = calculate_data_quality(
        fixture,
        home,
        away,
    )

    result = {
        "fixture": fixture,
        "quality": quality,
        "quality_notes": notes,
        "quality_breakdown": breakdown,
        "history": {
            "home_matches": home["matches"],
            "away_matches": away["matches"],
        },
        "model": None,
        "monte_carlo": None,
        "stress_test": None,
        "bootstrap": None,
        "advanced_models": None,
        "decision": "ANALİZ DIŞI",
        "limitations": [],
    }

    # Veri kalitesi kontrolü: Gelişmiş modeller bu eşik geçilmeden çalışmaz.
    if quality < MIN_DATA_QUALITY:
        result["decision"] = "VERİ KALİTESİ YETERSİZ"

        result["limitations"].append(
            f"Veri kalitesi {quality}/100. "
            f"Gerekli eşik {MIN_DATA_QUALITY}/100."
        )

        return result

    advanced_home_expected = None
    advanced_away_expected = None
    advanced_home_sd = None
    advanced_away_sd = None

    if sport == "football":

        home_lambda, away_lambda = football_expected_goals(
            home,
            away,
        )

        mc = football_monte_carlo(
            home_lambda,
            away_lambda,
        )

        stress = football_stress_test(
            home_lambda,
            away_lambda,
        )

        bootstrap = football_bootstrap(
            home,
            away,
        )

        result["model"] = {
            "type": "Temel Poisson",
            "home_expected_goals": home_lambda,
            "away_expected_goals": away_lambda,
        }

        # Gelişmiş modeller için beklenen gol değerleri.
        advanced_home_expected = home_lambda
        advanced_away_expected = away_lambda

        advanced_home_sd = math.sqrt(max(0.05, home_lambda))
        advanced_away_sd = math.sqrt(max(0.05, away_lambda))

        result["limitations"].extend([
            "Dixon-Coles uygulanmadı.",
            "xG/xGA ve lig ortalaması kullanılmadı.",
            "Rakip gücü düzeltmesi yapılmadı.",
            "Hakem, kadro ve sakatlık verileri kullanılmadı.",
            "Ev/deplasman ayrımlı geçmiş modeli kullanılmadı.",
            "Bağımsız ikinci kaynakla doğrulama yapılmadı.",
        ])

    elif sport == "basketball":

        home_expected, away_expected = (
            basketball_expected_points(home, away)
        )

        home_sd = (
            home["scored_std"]
            or max(8.0, home_expected * 0.10)
        )

        away_sd = (
            away["scored_std"]
            or max(8.0, away_expected * 0.10)
        )

        mc = basketball_monte_carlo(
            home_expected,
            away_expected,
            home_sd,
            away_sd,
        )

        stress = basketball_stress_test(
            home_expected,
            away_expected,
            home_sd,
            away_sd,
        )

        bootstrap = basketball_bootstrap(
            home,
            away,
        )

        result["model"] = {
            "type": "Temel basketbol skor dağılımı",
            "home_expected_points": home_expected,
            "away_expected_points": away_expected,
            "home_score_sd": home_sd,
            "away_score_sd": away_sd,
        }

        # Gelişmiş modeller için beklenen sayı ve standart sapma.
        advanced_home_expected = home_expected
        advanced_away_expected = away_expected
        advanced_home_sd = home_sd
        advanced_away_sd = away_sd

        result["limitations"].extend([
            "Pace verisi kullanılmadı.",
            "Hücum ve savunma rating verisi kullanılmadı.",
            "Oyuncu rotasyonu ve sakatlıklar kullanılmadı.",
            "Dinlenme ve back-to-back verileri kullanılmadı.",
            "Uzatma süresi ayrıca modellenmedi.",
            "Bağımsız ikinci kaynakla doğrulama yapılmadı.",
        ])

    else:
        raise ValueError(
            f"Desteklenmeyen spor: {sport}"
        )

   
    # Simülasyon sonuçlarının gerçek tekrar sayıları doğrulanır.
    simulation_checks = (
        ("Monte Carlo", mc, MONTE_CARLO_RUNS),
        ("Stres testi", stress, STRESS_RUNS),
        ("Bootstrap", bootstrap, BOOTSTRAP_RUNS),
    )

    for name, simulation, expected_runs in simulation_checks:
        if not isinstance(simulation, dict):
            raise TypeError(
                f"{name} sonucu sözlük formatında değil."
            )

        actual_runs = simulation.get("runs")

        if (
            isinstance(actual_runs, bool)
            or not isinstance(actual_runs, int)
        ):
            raise ValueError(
                f"{name} gerçek tekrar sayısı geçersiz."
            )

        if actual_runs != expected_runs:
            raise ValueError(
                f"{name} tekrar sayısı uyuşmuyor: "
                f"{actual_runs}/{expected_runs}"
            )

    result["monte_carlo"] = mc
    result["stress_test"] = stress
    result["bootstrap"] = bootstrap


    # V7.3 gelişmiş model entegrasyonu.
    # Hata oluşursa ana analiz sonuçları korunur.
    try:
        result["advanced_models"] = run_advanced_models(
            sport=sport,
            home_history=home_history,
            away_history=away_history,
            home_expected=advanced_home_expected,
            away_expected=advanced_away_expected,
            home_sd=advanced_home_sd,
            away_sd=advanced_away_sd,
            seed=RANDOM_SEED,
        )

    except Exception as exc:
        result["advanced_models"] = {
            "status": "ERROR",
            "error": str(exc),
        }

        result["limitations"].append(
            "Gelişmiş modeller çalıştırılamadı: "
            f"{str(exc)}"
        )

    result["decision"] = "İSTATİSTİKSEL TAHMİN HAZIR"
    return result
    



def build_ai_brief(
    football_results: list[dict],
    basketball_results: list[dict],
) -> str:
    """
    Gemini ve OpenRouter için kontrollü boyutta rapor hazırlar.

    Maç blokları bütün olarak eklenir veya tamamen atlanır.
    Gelişmiş model durumları mümkün olduğunca korunur.
    """

    MAX_TOTAL_CHARS = 45_000
    MAX_MATCHES_PER_SPORT = AI_MAX_MATCHES_PER_SPORT
    MAX_ADVANCED_CHARS_PER_MATCH = 2_500

    header = [
        f"ENGINE VERSION: {ENGINE_VERSION}",
        f"REPORT TIME: {utc_iso()}",
        "AI ROLE: Statistical report critic only.",
        "AI MUST NOT alter Python calculations.",
        "AI MUST NOT invent odds or missing data.",
        "AI MUST NOT claim independent statistical validation.",
        "AI MUST distinguish RUN from NOT_RUN models.",
        "AI MUST NOT treat model count as accuracy.",
        "",
        "SIMULATION TARGETS:",
        f"Monte Carlo: {MONTE_CARLO_RUNS}",
        f"Stress test: {STRESS_RUNS}",
        f"Bootstrap: {BOOTSTRAP_RUNS}",
        "",
        "Only recorded simulation objects represent completed simulations.",
        "",
        "ADVANCED MODEL RULES:",
        "RUN means the calculation was executed.",
        "NOT_RUN means no model prediction was produced.",
        "A RUN status is not proof of predictive accuracy.",
        "Model agreement is not independent validation.",
        "",
    ]

    footer = [
        "",
        "USER ODDS: Not supplied.",
        "EXPECTED VALUE: Not calculated.",
        "BETTING RECOMMENDATION: Do not invent one.",
        "",
        "EVALUATION REQUIREMENTS:",
        "1. Model limitations.",
        "2. Data quality and sample size.",
        "3. Implausible or inconsistent outputs.",
        "4. Risks of overconfidence.",
        "5. Unsupported claims.",
        "6. Differences between primary and advanced models.",
        "7. Models that were not run and why.",
        "8. Improvements possible without inventing data.",
        "",
        "IMPORTANT:",
        "Agreement between models is not independent validation.",
        "Do not claim predictive accuracy without historical testing.",
        "Do not recommend a bet without user-provided odds.",
    ]

    def serialize_compact(value: Any) -> str:
        return json.dumps(
            value,
            ensure_ascii=False,
            separators=(",", ":"),
            default=str,
        )

    def collect_model_statuses(value: Any, path: str = "") -> dict:
        """İç içe model çıktılarındaki RUN/NOT_RUN/ERROR durumlarını toplar."""

        statuses = {}

        if isinstance(value, dict):
            status = value.get("status")

            if status in ("RUN", "NOT_RUN", "ERROR"):
                entry = {"status": status}

                if value.get("reason") is not None:
                    entry["reason"] = value["reason"]

                statuses[path or "root"] = entry

            for key, child in value.items():
                if isinstance(child, (dict, list)):
                    child_path = f"{path}.{key}" if path else str(key)
                    statuses.update(
                        collect_model_statuses(child, child_path)
                    )

        elif isinstance(value, list):
            for index, child in enumerate(value):
                child_path = f"{path}[{index}]"
                statuses.update(
                    collect_model_statuses(child, child_path)
                )

        return statuses

    def advanced_summary(advanced: Any) -> dict:
        if not isinstance(advanced, dict):
            return {
                "status": "UNAVAILABLE",
                "reason": "Advanced model results unavailable.",
            }

        summary = {
            "engine": advanced.get("engine"),
            "sport": advanced.get("sport"),
            "summary": advanced.get("summary"),
            "models": {},
        }

        model_keys = [
            "markov_chain",
            "bayesian_predictive",
            "poisson_regression",
            "latin_hypercube",
            "scenario_analysis",
            "bayesian_network",
            "hidden_markov_model",
            "neural_network",
            "particle_swarm",
            "genetic_algorithm",
        ]

        important_fields = {
            "status",
            "reason",
            "matches",
            "method",
            "runs",
            "runs_per_scenario",
            "home_win",
            "draw",
            "away_win",
            "home_mean",
            "away_mean",
            "total_mean",
            "last_state",
            "next_state_probabilities",
            "next_score_trend_estimate",
            "parameter_range",
            "scenarios",
            "note",
        }

        for key in model_keys:
            model = advanced.get(key)

            if model is None:
                summary["models"][key] = {
                    "status": "UNAVAILABLE",
                    "reason": "No result recorded.",
                }
            elif isinstance(model, dict):
                if model.get("status") in ("RUN", "NOT_RUN", "ERROR"):
                    summary["models"][key] = {
                        field: value
                        for field, value in model.items()
                        if field in important_fields
                    }
                else:
                    summary["models"][key] = model
            else:
                summary["models"][key] = {
                    "status": "UNKNOWN",
                    "value": model,
                }

        if advanced.get("status") == "ERROR":
            summary["error"] = advanced.get("error")

        return summary

    def make_match_block(result: dict) -> str:
        fixture = result.get("fixture") or {}

        match_lines = [
            "",
            (
                f"### {fixture.get('home_name', 'Unknown')} "
                f"- {fixture.get('away_name', 'Unknown')}"
            ),
            f"Competition: {fixture.get('competition', 'Unknown')}",
            f"Kickoff: {fixture.get('kickoff', 'Unknown')}",
            f"Data quality: {result.get('quality', 'Unknown')}/100",
            f"Decision: {result.get('decision', 'Unknown')}",
            f"Model: {serialize_compact(result.get('model'))}",
            f"Monte Carlo: {serialize_compact(result.get('monte_carlo'))}",
            f"Stress test: {serialize_compact(result.get('stress_test'))}",
            f"Bootstrap: {serialize_compact(result.get('bootstrap'))}",
            f"Limitations: {serialize_compact(result.get('limitations', []))}",
        ]

        advanced = advanced_summary(
            result.get("advanced_models")
        )

        advanced_json = serialize_compact(advanced)

        if len(advanced_json) > MAX_ADVANCED_CHARS_PER_MATCH:
            for model_data in advanced.get("models", {}).values():
                if isinstance(model_data, dict) and "scenarios" in model_data:
                    model_data["scenarios"] = {
                        "omitted": True,
                        "reason": "AI brief size limit.",
                    }

            advanced_json = serialize_compact(advanced)

        if len(advanced_json) > MAX_ADVANCED_CHARS_PER_MATCH:
            original_advanced = result.get("advanced_models")

            advanced = {
                "status": "COMPACTED_SIZE_LIMIT",
                "engine": advanced.get("engine"),
                "sport": advanced.get("sport"),
                "summary": advanced.get("summary"),
                "model_statuses": collect_model_statuses(
                    original_advanced
                ),
                "note": (
                    "Detailed advanced model values omitted to respect "
                    "the per-match size limit. Model execution statuses "
                    "are retained."
                ),
            }

            advanced_json = serialize_compact(advanced)

        match_lines.extend([
            "ADVANCED MODELS:",
            advanced_json,
        ])

        return "\n".join(match_lines)

    sports = []

    for sport, results in (
        ("FOOTBALL", football_results),
        ("BASKETBALL", basketball_results),
    ):
        completed = [
            item for item in results
            if isinstance(item, dict)
            and item.get("monte_carlo") is not None
        ]

        candidates = completed[:MAX_MATCHES_PER_SPORT]

        sports.append({
            "name": sport,
            "total": len(results),
            "completed": len(completed),
            "blocks": [
                make_match_block(item)
                for item in candidates
            ],
            "selected": [],
        })

    def render_report() -> str:
        report_lines = list(header)

        for section in sports:
            report_lines.extend([
                "",
                f"## {section['name']}",
                f"Total fixtures: {section['total']}",
                (
                    "Completed statistical analyses: "
                    f"{section['completed']}"
                ),
                "",
            ])

            report_lines.extend(section["selected"])

            omitted = len(section["blocks"]) - len(section["selected"])

            omitted += max(
                0,
                section["completed"] - MAX_MATCHES_PER_SPORT,
            )

            if omitted > 0:
                report_lines.append(
                    f"{omitted} completed analyses omitted due to "
                    "match limit or report size limit."
                )

        report_lines.extend(footer)
        return "\n".join(report_lines)

    # Önce başlıklar ve rapor sonu için gereken alan kontrol edilir.
    empty_report = render_report()

    if len(empty_report) > MAX_TOTAL_CHARS:
        return "\n".join([
            f"ENGINE VERSION: {ENGINE_VERSION}",
            f"REPORT TIME: {utc_iso()}",
            "REPORT ERROR: Fixed report sections exceed size limit.",
            "No match data was partially included.",
        ])[:MAX_TOTAL_CHARS]

    # Maç blokları yalnızca tamamı sığarsa eklenir.
    for section in sports:
        for block in section["blocks"]:
            section["selected"].append(block)

            if len(render_report()) > MAX_TOTAL_CHARS:
                section["selected"].pop()
                break

    report = render_report()

    # Son güvenlik kontrolü.
    if len(report) > MAX_TOTAL_CHARS:
        return "\n".join([
            f"ENGINE VERSION: {ENGINE_VERSION}",
            f"REPORT TIME: {utc_iso()}",
            "REPORT ERROR: Safe size limit reached.",
            "No partial match or JSON data was included.",
        ])

    return report




# ============================================================
# GEMINI
# ============================================================

def call_gemini(
    statistical_report: str,
    prompt: str,
) -> Optional[str]:

    if not GEMINI_API_KEY:
        log("Gemini API anahtarı tanımlı değil.")
        return None

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{GEMINI_MODEL}:generateContent"
    )

    instruction = f"""
{prompt}

ZORUNLU KURALLAR:
1. Python hesaplamalarını değiştirme.
2. Olmayan veri, sakatlık, kadro veya oran uydurma.
3. Yapılmayan analizleri yapılmış gibi gösterme.
4. Gerçek simülasyon tekrar sayılarını kullan.
5. Veri kalitesi 80 altındaki maçı destekleme.
6. Kullanıcı oran sağlamadıysa EV hesaplama.
7. Tahmin olasılığı ile bahis önerisini ayır.
8. Model sınırlamalarını açıkça belirt.
9. SportScore fikstür kapsamının sınırlı olduğunu belirt.
10. Kesin kazanç garantisi verme.
11. AI yorumunu bağımsız istatistiksel doğrulama sayma.

PYTHON RAPORU:
{statistical_report}
"""

    payload = {
        "contents": [{
            "parts": [{
                "text": instruction
            }]
        }],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 4000,
        },
    }

    try:
        response = HTTP.post(
            url,
            params={"key": GEMINI_API_KEY},
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        data = response.json()
        candidates = data.get("candidates", [])

        if not candidates:
            log("Gemini boş yanıt döndürdü.")
            return None

        parts = (
            candidates[0]
            .get("content", {})
            .get("parts", [])
        )

        answer = "\n".join(
            part.get("text", "")
            for part in parts
            if isinstance(part, dict)
        ).strip()

        return answer or None

    except requests.HTTPError as exc:
        response = exc.response

        status = (
            response.status_code
            if response is not None else "?"
        )

        detail = (
            response.text[:400]
            if response is not None else ""
        )

        log(
            f"Gemini HTTP hatası: {status} | {detail}"
        )

    except requests.RequestException as exc:
        log(
            f"Gemini bağlantı hatası: {type(exc).__name__}"
        )

    except (ValueError, KeyError, TypeError) as exc:
        log(
            f"Gemini yanıt hatası: {type(exc).__name__}"
        )

    return None


# ============================================================
# OPENROUTER SECONDARY CRITIC
# ============================================================


def call_openrouter(
    statistical_report: str,
    gemini_report: Optional[str],
    prompt: str,
) -> Optional[str]:
    """
    OpenRouter üzerinden ikincil AI eleştirisi gerçekleştirir.

    Python hesaplamalarını değiştirmez.
    Gemini değerlendirmesini bağımsız doğrulama saymaz.
    API ve yanıt hatalarını kontrollü şekilde yönetir.
    """

    if not OPENROUTER_API_KEY:
        log("OpenRouter API anahtarı tanımlı değil.")
        return None

    if not isinstance(statistical_report, str) or not statistical_report.strip():
        log("OpenRouter: İstatistiksel rapor boş veya geçersiz.")
        return None

    if not isinstance(prompt, str):
        prompt = ""

    if gemini_report is not None and not isinstance(gemini_report, str):
        gemini_report = str(gemini_report)

    system_prompt = f"""
Sen QUANTITATIVE RISK ENGINE sisteminin
ikincil ve eleştirel AI değerlendirme katmanısın.

GÖREVİN:
Python tarafından üretilen istatistiksel raporu
ve Gemini değerlendirmesini eleştirel biçimde incelemek.

TEMEL KURALLAR:

1. Python hesaplamalarını yeniden yapma veya değiştirme.
2. Python tarafından üretilmeyen sonuçları gerçekmiş gibi gösterme.
3. Gemini görüşünü bağımsız istatistiksel doğrulama sayma.
4. Eksik veri, oran, sakatlık veya kadro bilgisi uydurma.
5. Gerçekleştirilmemiş simülasyonları yapılmış gibi gösterme.
6. RUN ve NOT_RUN durumlarını birbirinden ayır.
7. Model sayısını doğruluk veya güvenilirlik kanıtı sayma.
8. Veri kalitesi 80/100 altındaki maçları destekleme.
9. Kullanıcı oran sağlamadıysa beklenen değer veya
   bahis kârlılığı iddiasında bulunma.
10. Tahmin olasılığı ile bahis önerisini birbirinden ayır.
11. Kesin kazanç garantisi verme.
12. Eksik verileri açıkça belirt.
13. Birbirleriyle çelişen model sonuçlarını gizleme.
14. Tarihsel performans testi olmadan tahmin doğruluğu
    hakkında kesin iddiada bulunma.
15. Güvenilir fırsat bulunmuyorsa bahis yapılmamasını belirt.

SİSTEMİN ANA ANALİZ PROMPT'U:

{prompt}

DEĞERLENDİRME YAKLAŞIMI:

Python raporu temel referanstır.
Gemini raporu yalnızca ikinci bir AI yorumudur.
İki AI modelinin aynı sonuca ulaşması bağımsız
istatistiksel doğrulama anlamına gelmez.

Python verileriyle çelişen AI yorumlarını açıkça belirt.
"""

    user_prompt = f"""
Aşağıdaki verileri eleştirel olarak değerlendir.

==============================
PYTHON İSTATİSTİKSEL RAPORU
==============================

{statistical_report}

==============================
GEMINI DEĞERLENDİRMESİ
==============================

{gemini_report or "Gemini yanıtı alınamadı."}

==============================
ZORUNLU DEĞERLENDİRME
==============================

1. Kritik hesaplama veya mantık tutarsızlıkları.
2. Veri kalitesi ve örneklem yeterliliği.
3. Model sınırlamaları.
4. Monte Carlo, stres testi ve bootstrap sonuçlarının
   raporla tutarlılığı.
5. RUN / NOT_RUN / ERROR durumlarının doğruluğu.
6. Gelişmiş modeller arasındaki farklılıklar.
7. Gemini yorumundaki hatalar veya aşırı iddialar.
8. Python raporuyla uyuşmayan noktalar.
9. Eksik veri kaynaklı belirsizlikler.
10. Aşırı güven ve yanlış pozitif riskleri.
11. Veri uydurmadan yapılabilecek iyileştirmeler.
12. Genel değerlendirme ve güvenilirlik.

SONUÇ:

Python hesaplamalarını değiştirmeden,
raporun güvenilirliğini ve sınırlamalarını açıkla.

Kullanıcı oran sağlamadıysa bahis önerisi üretme.
Güvenilir bir fırsat yoksa bunu açıkça belirt.
"""

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        "temperature": 0.2,
        "max_tokens": 8000,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "HTTP-Referer": "https://github.com/yusuftaskin0/Para-Kazanma",
        "X-OpenRouter-Title": "Quantitative Risk Engine",
    }

    try:
        response = HTTP.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            log("OpenRouter geçersiz JSON yanıtı döndürdü.")
            return None

        choices = data.get("choices")

        if not isinstance(choices, list) or not choices:
            error = data.get("error")

            if isinstance(error, dict):
                error_message = error.get(
                    "message",
                    "Bilinmeyen API hatası.",
                )
                log(f"OpenRouter API hatası: {error_message}")
            else:
                log("OpenRouter boş veya geçersiz choices döndürdü.")

            return None

        first_choice = choices[0]

        if not isinstance(first_choice, dict):
            log("OpenRouter geçersiz choice nesnesi döndürdü.")
            return None

        message = first_choice.get("message")

        if not isinstance(message, dict):
            log("OpenRouter message alanı bulunamadı.")
            return None

        content = message.get("content")

        if isinstance(content, list):
            text_parts = []

            for item in content:
                if not isinstance(item, dict):
                    continue

                if item.get("type") == "text":
                    text_value = item.get("text")

                    if isinstance(text_value, str) and text_value.strip():
                        text_parts.append(text_value.strip())

            content = "\n".join(text_parts)

        if not isinstance(content, str) or not content.strip():
            finish_reason = first_choice.get("finish_reason")

            log(
                "OpenRouter yanıt içeriği boş veya geçersiz. "
                f"Finish reason: {finish_reason}"
            )

            return None

        content = content.strip()

        log(
            "OpenRouter değerlendirmesi başarıyla alındı. "
            f"Model: {OPENROUTER_MODEL} | "
            f"Yanıt uzunluğu: {len(content)} karakter."
        )

        return content

    except requests.HTTPError as exc:
        response = exc.response

        status = (
            response.status_code
            if response is not None
            else "?"
        )

        detail = (
            response.text[:400]
            if response is not None
            else ""
        )

        log(
            f"OpenRouter HTTP hatası: {status} | {detail}"
        )

    except requests.Timeout:
        log("OpenRouter zaman aşımı hatası.")

    except requests.ConnectionError:
        log("OpenRouter bağlantı hatası.")

    except requests.RequestException as exc:
        log(
            "OpenRouter istek hatası: "
            f"{type(exc).__name__}"
        )

    except (ValueError, KeyError, TypeError, IndexError) as exc:
        log(
            "OpenRouter yanıt işleme hatası: "
            f"{type(exc).__name__}"
        )

    except Exception as exc:
        log(
            "OpenRouter beklenmeyen hata: "
            f"{type(exc).__name__}"
        )

    return None


# ============================================================
# REPORT FORMATTING
# ============================================================

def percentage(value: Any) -> str:
    number = safe_float(value)

    if number is None:
        return "Hesaplanamadı"

    return f"%{number * 100:.2f}"




def format_match(result: dict) -> str:
    """Maç analizini güvenli ve okunabilir Markdown raporuna dönüştürür."""

    if not isinstance(result, dict):
        return "Maç sonucu geçersiz biçimde oluşturulmuş.\n\n---\n\n"

    fixture = result.get("fixture") or {}

    if not isinstance(fixture, dict):
        fixture = {}

    history = result.get("history") or {}

    if not isinstance(history, dict):
        history = {}

    lines = [
        (
            f"## {fixture.get('home_name', 'Bilinmeyen takım')} "
            f"- {fixture.get('away_name', 'Bilinmeyen takım')}"
        ),
        "",
        f"- Spor: {fixture.get('sport', 'Bilinmiyor')}",
        f"- Organizasyon: {fixture.get('competition', 'Bilinmiyor')}",
        f"- Başlangıç: {fixture.get('kickoff', 'Bilinmiyor')}",
        f"- Gerçek maç kimliği: {fixture.get('real_id') or 'Yok'}",
        f"- Veri kalitesi: {result.get('quality', 'Bilinmiyor')}/100",
        f"- Karar: {result.get('decision', 'Belirtilmedi')}",
        f"- Ev sahibi geçmiş maç: {history.get('home_matches', 0)}",
        f"- Deplasman geçmiş maç: {history.get('away_matches', 0)}",
    ]

    # VERİ KALİTESİ
    quality_breakdown = result.get("quality_breakdown")

    if isinstance(quality_breakdown, dict) and quality_breakdown:
        lines.extend([
            "",
            "### Veri kalite dağılımı",
        ])

        for key, value in quality_breakdown.items():
            lines.append(f"- {key}: {value}")

    # TEMEL MODEL
    model = result.get("model")

    if isinstance(model, dict) and model:
        lines.extend([
            "",
            f"### Model: {model.get('type', 'Bilinmiyor')}",
        ])

        for key, value in model.items():
            if key == "type":
                continue

            try:
                lines.append(f"- {key}: {float(value):.3f}")
            except (TypeError, ValueError, OverflowError):
                lines.append(f"- {key}: {value}")

    # SİMÜLASYON SONUÇLARI
    simulation_sections = (
        ("monte_carlo", "Monte Carlo"),
        ("stress_test", "Stres testi"),
        ("bootstrap", "Bootstrap"),
    )

    for section, title in simulation_sections:
        data = result.get(section)

        if not isinstance(data, dict) or not data:
            continue

        runs = data.get("runs", 0)

        try:
            runs_text = f"{int(runs):,}"
        except (TypeError, ValueError, OverflowError):
            runs_text = "Bilinmiyor"

        lines.extend([
            "",
            f"### {title} ({runs_text} tekrar)",
        ])

        for key, value in data.items():
            if key == "runs":
                continue

            if key.endswith("_mean"):
                try:
                    lines.append(f"- {key}: {float(value):.2f}")
                except (TypeError, ValueError, OverflowError):
                    lines.append(f"- {key}: {value}")
            else:
                lines.append(f"- {key}: {percentage(value)}")

    # V7.3 GELİŞMİŞ MODEL SONUÇLARI
    advanced = result.get("advanced_models")

    if isinstance(advanced, dict) and advanced:
        lines.extend([
            "",
            "### V7.3 Gelişmiş Modeller",
            f"- Motor: {advanced.get('engine', 'Bilinmiyor')}",
            f"- Spor: {advanced.get('sport', 'Bilinmiyor')}",
            f"- Durum: {advanced.get('status', 'Belirtilmedi')}",
        ])

        summary = advanced.get("summary")

        if isinstance(summary, dict) and summary:
            lines.extend([
                "",
                "#### Model durum özeti",
                (
                    "- Çalışan durum kayıtları: "
                    f"{summary.get('run_status_records', 0)}"
                ),
                (
                    "- Çalıştırılmayan durum kayıtları: "
                    f"{summary.get('not_run_status_records', 0)}"
                ),
                f"- Açıklama: {summary.get('note', '')}",
            ])

        model_sections = [
            ("markov_chain", "Markov Chain"),
            ("bayesian_predictive", "Bayesian Predictive"),
            ("poisson_regression", "Poisson Regression"),
            ("latin_hypercube", "Latin Hypercube Sampling"),
            ("scenario_analysis", "Scenario Analysis"),
            ("bayesian_network", "Bayesian Network"),
            ("hidden_markov_model", "Hidden Markov Model"),
            ("neural_network", "Neural Network"),
            ("particle_swarm", "Particle Swarm Optimization"),
            ("genetic_algorithm", "Genetic Algorithm"),
        ]

        for key, title in model_sections:
            data = advanced.get(key)

            if data is None:
                continue

            lines.extend([
                "",
                f"#### {title}",
            ])

            try:
                formatted = json.dumps(
                    data,
                    ensure_ascii=False,
                    indent=2,
                    default=str,
                )

                lines.extend([
                    "```json",
                    formatted,
                    "```",
                ])

            except (TypeError, ValueError, OverflowError) as exc:
                lines.append(
                    f"Sonuç biçimlendirilemedi: {type(exc).__name__}"
                )

        if advanced.get("status") == "ERROR":
            lines.extend([
                "",
                "#### Gelişmiş model hata bilgisi",
                f"- {advanced.get('error', 'Bilinmeyen hata')}",
            ])

    # VERİ KALİTESİ UYARILARI
    quality_notes = result.get("quality_notes")

    if isinstance(quality_notes, (list, tuple)) and quality_notes:
        lines.extend([
            "",
            "### Veri kalite uyarıları",
        ])

        lines.extend(
            f"- {note}"
            for note in quality_notes
        )

    # MODEL SINIRLAMALARI
    limitations = result.get("limitations")

    if isinstance(limitations, (list, tuple)) and limitations:
        lines.extend([
            "",
            "### Model sınırlamaları",
        ])

        lines.extend(
            f"- {item}"
            for item in limitations
        )

    # BAHİS VE GÜVENLİK NOTLARI
    lines.extend([
        "",
        "### Bahis değerlendirmesi",
        "",
        (
            "- Kullanıcı tarafından güncel Misli oranı "
            "sağlanmadığı için EV hesaplanmadı."
        ),
        (
            "- Olasılık tahminleri kesin sonuç veya "
            "kazanç garantisi değildir."
        ),
        (
            "- Simülasyon sonuçları yalnızca mevcut "
            "veri ve model varsayımları kapsamında değerlendirilmelidir."
        ),
        (
            "- AI yorumları bağımsız istatistiksel doğrulama "
            "olarak kabul edilmemelidir."
        ),
        "",
        "---",
        "",
    ])

    return "\n".join(lines)










# ============================================================
# PREDICTION STORAGE
# ============================================================


def load_existing_prediction_ids() -> set[str]:
    """Kayıtlı tahmin geçmişinden geçerli fixture ID değerlerini yükler."""

    existing: set[str] = set()

    if not PREDICTIONS_FILE.exists():
        return existing

    try:
        with PREDICTIONS_FILE.open(
            "r",
            encoding="utf-8",
        ) as file:

            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue

                try:
                    item = json.loads(line)

                except json.JSONDecodeError:
                    log(
                        f"Tahmin geçmişinde geçersiz JSON satırı atlandı: "
                        f"{line_number}"
                    )
                    continue

                if not isinstance(item, dict):
                    log(
                        f"Tahmin geçmişinde geçersiz kayıt türü atlandı: "
                        f"{line_number}"
                    )
                    continue

                key = item.get("fixture_id")

                if key is None:
                    continue

                normalized_key = str(key).strip()

                if normalized_key:
                    existing.add(normalized_key)

    except (OSError, UnicodeError) as exc:
        log(
            f"Tahmin geçmişi okunamadı: {type(exc).__name__}"
        )

    return existing




def save_predictions(results: list[dict]) -> int:
    """Geçerli ve gelecekteki tahminleri JSONL dosyasına kaydeder."""

    if not isinstance(results, list) or not results:
        return 0

    saved = 0
    now = utc_now()

    existing = load_existing_prediction_ids()

    for result in results:

        if not isinstance(result, dict):
            continue

        fixture = result.get("fixture")

        if not isinstance(fixture, dict):
            continue

        quality = result.get("quality")

        if (
            not isinstance(quality, (int, float))
            or isinstance(quality, bool)
            or quality < MIN_DATA_QUALITY
        ):
            continue

        monte_carlo = result.get("monte_carlo")
        stress_test = result.get("stress_test")
        bootstrap = result.get("bootstrap")
        model = result.get("model")
        quality_breakdown = result.get("quality_breakdown")

        if not isinstance(monte_carlo, dict):
            continue

        if not isinstance(stress_test, dict):
            continue

        if not isinstance(bootstrap, dict):
            continue

        if not isinstance(model, dict):
            continue

        if not isinstance(quality_breakdown, dict):
            continue

        fixture_id = fixture.get("id")
        real_match_id = fixture.get("real_id")

        if fixture_id is None or real_match_id is None:
            continue

        key = str(fixture_id).strip()

        if not key or key in existing:
            continue

        kickoff = parse_datetime(fixture.get("kickoff"))

        if kickoff is None or kickoff <= now:
            continue

        required_fields = (
            "sport",
            "home_name",
            "away_name",
            "competition",
        )

        if any(
            not fixture.get(field)
            for field in required_fields
        ):
            continue

        prediction = {
            "engine_version": ENGINE_VERSION,
            "fixture_id": key,
            "real_match_id": real_match_id,
            "sport": fixture["sport"],
            "home": fixture["home_name"],
            "away": fixture["away_name"],
            "competition": fixture["competition"],
            "kickoff": kickoff.isoformat(),
            "recorded_at": now.isoformat(),
            "data_quality": quality,
            "quality_breakdown": quality_breakdown,
            "model": model,
            "monte_carlo": monte_carlo,
            "stress_test": stress_test,
            "bootstrap": bootstrap,
            "advanced_models": result.get("advanced_models"),
            "odds": None,
            "odds_note": "Kullanıcı oran sağlamadı.",
            "result_status": "PENDING",
        }

        try:
            append_jsonl(
                PREDICTIONS_FILE,
                prediction,
            )

        except (OSError, TypeError, ValueError) as exc:
            log(
                f"Tahmin kaydedilemedi ({key}): "
                f"{type(exc).__name__}"
            )
            continue

        existing.add(key)
        saved += 1

    return saved



# ============================================================
# PERSISTENT MEMORY
# ============================================================


def update_memory(
    football_count: int,
    basketball_count: int,
    prediction_count: int,
) -> None:
    """Sistem çalışma geçmişini güvenli şekilde günceller."""

    default = {
        "engine_version": ENGINE_VERSION,
        "runs": 0,
        "football_matches_seen": 0,
        "basketball_matches_seen": 0,
        "predictions_saved": 0,
        "last_run": None,
    }

    def nonnegative_int(value: Any) -> int:
        if isinstance(value, bool):
            return 0

        try:
            return max(0, int(value))

        except (ValueError, TypeError, OverflowError):
            return 0

    football_count = nonnegative_int(football_count)
    basketball_count = nonnegative_int(basketball_count)
    prediction_count = nonnegative_int(prediction_count)

    memory = safe_json_load(
        MEMORY_FILE,
        default.copy(),
    )

    if not isinstance(memory, dict):
        memory = default.copy()

    memory["engine_version"] = ENGINE_VERSION

    memory["runs"] = (
        nonnegative_int(memory.get("runs")) + 1
    )

    memory["football_matches_seen"] = (
        nonnegative_int(
            memory.get("football_matches_seen")
        )
        + football_count
    )

    memory["basketball_matches_seen"] = (
        nonnegative_int(
            memory.get("basketball_matches_seen")
        )
        + basketball_count
    )

    memory["predictions_saved"] = (
        nonnegative_int(
            memory.get("predictions_saved")
        )
        + prediction_count
    )

    memory["last_run"] = utc_iso()

    try:
        atomic_json_save(
            MEMORY_FILE,
            memory,
        )

    except (OSError, TypeError, ValueError) as exc:
        log(
            f"Kalıcı hafıza kaydedilemedi: "
            f"{type(exc).__name__}"
        )



# ============================================================
# TELEGRAM
# ============================================================


def split_telegram_message(
    message: str,
) -> list[str]:
    """Mesajı Telegram uzunluk sınırına uygun parçalara böler."""

    if not isinstance(message, str):
        return []

    message = message.strip()

    if not message:
        return []

    if (
        not isinstance(MAX_TELEGRAM_LENGTH, int)
        or isinstance(MAX_TELEGRAM_LENGTH, bool)
        or MAX_TELEGRAM_LENGTH <= 0
    ):
        log("Telegram mesaj uzunluğu ayarı geçersiz.")
        return [message]

    chunks = []

    while len(message) > MAX_TELEGRAM_LENGTH:

        split_at = message.rfind(
            "\n",
            0,
            MAX_TELEGRAM_LENGTH + 1,
        )

        if split_at <= 0:
            split_at = MAX_TELEGRAM_LENGTH

        chunk = message[:split_at].strip()

        if chunk:
            chunks.append(chunk)

        message = message[split_at:].lstrip()

    if message:
        chunks.append(message)

    return chunks




def build_telegram_summary(
    football_results: list[dict],
    basketball_results: list[dict],
    saved_predictions: int,
) -> str:
    """Telegram için güvenli ve doğru analiz özeti oluşturur."""

    if not isinstance(football_results, list):
        football_results = []

    if not isinstance(basketball_results, list):
        basketball_results = []

    football_results = [
        item for item in football_results
        if isinstance(item, dict)
    ]

    basketball_results = [
        item for item in basketball_results
        if isinstance(item, dict)
    ]

    all_results = football_results + basketball_results

    ready = sum(
        1 for item in all_results
        if isinstance(item.get("monte_carlo"), dict)
        and isinstance(item.get("stress_test"), dict)
        and isinstance(item.get("bootstrap"), dict)
    )

    blocked = sum(
        1 for item in all_results
        if item.get("decision") == "VERİ KALİTESİ YETERSİZ"
    )

    errors = sum(
        1 for item in all_results
        if item.get("decision") == "ANALİZ HATASI"
    )

    if (
        not isinstance(saved_predictions, int)
        or isinstance(saved_predictions, bool)
        or saved_predictions < 0
    ):
        saved_predictions = 0

    return "\n".join([
        f"QUANTITATIVE RISK ENGINE V{ENGINE_VERSION}",
        "",
        f"Futbol fikstürü: {len(football_results)}",
        f"Basketbol fikstürü: {len(basketball_results)}",
        f"Simülasyonu tamamlanan: {ready}",
        f"Veri nedeniyle engellenen: {blocked}",
        f"Analiz hatası: {errors}",
        f"Kaydedilen tahmin: {saved_predictions}",
        "",
        "Misli oranı olmadığı için EV hesaplanmadı.",
        "",
        "Tam rapor:",
        (
            "https://github.com/yusuftaskin0/"
            "Para-Kazanma/blob/main/reports/latest.md"
        ),
    ])





def send_telegram(message: str) -> bool:
    """Mesajı Telegram'a kontrollü ve güvenli şekilde gönderir."""

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        log("Telegram bilgileri tanımlı değil.")
        return False

    chunks = split_telegram_message(message)

    if not chunks:
        log("Telegram'a gönderilecek geçerli mesaj bulunamadı.")
        return False

    url = (
        "https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    log(f"Telegram gönderim parçası: {len(chunks)}")

    max_attempts = 3

    for index, chunk in enumerate(chunks, start=1):
        sent = False

        for attempt in range(1, max_attempts + 1):
            try:
                response = HTTP.post(
                    url,
                    json={
                        "chat_id": TELEGRAM_CHAT_ID,
                        "text": chunk,
                        "disable_web_page_preview": True,
                    },
                    timeout=REQUEST_TIMEOUT,
                )

                response.raise_for_status()
                data = response.json()

                if not isinstance(data, dict):
                    log(
                        f"Telegram {index}. mesajında "
                        "geçersiz yanıt biçimi."
                    )
                    return False

                if data.get("ok") is not True:
                    log(
                        f"Telegram {index}. mesajı "
                        "API tarafından kabul edilmedi."
                    )
                    return False

                sent = True
                break

            except requests.HTTPError as exc:
                response = exc.response

                status = (
                    response.status_code
                    if response is not None
                    else None
                )

                detail = (
                    response.text[:400]
                    if response is not None
                    else ""
                )

                log(
                    f"Telegram HTTP hatası: "
                    f"{status} | {detail}"
                )

                retryable = (
                    isinstance(status, int)
                    and (
                        status == 429
                        or 500 <= status < 600
                    )
                )

                if not retryable or attempt == max_attempts:
                    return False

                delay = min(2 ** (attempt - 1), 10)

                if status == 429 and response is not None:
                    try:
                        error_data = response.json()

                        parameters = (
                            error_data.get("parameters", {})
                            if isinstance(error_data, dict)
                            else {}
                        )

                        retry_after = (
                            parameters.get("retry_after")
                            if isinstance(parameters, dict)
                            else None
                        )

                        if (
                            isinstance(retry_after, (int, float))
                            and not isinstance(retry_after, bool)
                            and retry_after >= 0
                        ):
                            delay = min(float(retry_after), 30)

                    except (ValueError, TypeError):
                        pass

                log(
                    f"Telegram {index}. mesajı "
                    f"{delay} saniye sonra yeniden denenecek."
                )
                time.sleep(delay)

            except (
                requests.ConnectionError,
                requests.Timeout,
            ) as exc:
                log(
                    "Telegram geçici bağlantı hatası: "
                    f"{type(exc).__name__}"
                )

                if attempt == max_attempts:
                    return False

                delay = min(2 ** (attempt - 1), 10)

                log(
                    f"Telegram {index}. mesajı "
                    f"{delay} saniye sonra yeniden denenecek."
                )
                time.sleep(delay)

            except requests.RequestException as exc:
                log(
                    "Telegram isteği başarısız: "
                    f"{type(exc).__name__}"
                )
                return False

            except (ValueError, TypeError):
                log("Telegram yanıtı çözümlenemedi.")
                return False

        if not sent:
            log(
                f"Telegram {index}. mesajı gönderilemedi."
            )
            return False

        if index < len(chunks):
            time.sleep(0.3)

    log("Telegram mesajlarının tamamı başarıyla gönderildi.")
    return True




# ============================================================
# SPORT EXECUTION
# ============================================================


def run_sport(
    client: SportScoreClient,
    sport: str,
) -> tuple[list[dict], dict]:
    """Bir spor dalının fikstürlerini güvenli şekilde analiz eder."""

    cache = {}

    info = {
        "seed_matches": 0,
        "teams_scanned": 0,
        "upcoming_found": 0,
        "error": None,
    }

    if sport not in ("football", "basketball"):
        info["error"] = f"Desteklenmeyen spor: {sport}"

        log(
            f"Spor analizi başlatılamadı: "
            f"desteklenmeyen spor ({sport})."
        )

        return [], info

    try:
        fixtures, api_count, team_count = (
            discover_upcoming_fixtures(
                client,
                sport,
                cache,
            )
        )

        if not isinstance(fixtures, list):
            raise TypeError(
                "Fikstür keşfi liste döndürmedi."
            )

        info["seed_matches"] = api_count
        info["teams_scanned"] = team_count
        info["upcoming_found"] = len(fixtures)

    except Exception as exc:
        info["error"] = (
            f"{type(exc).__name__}: {str(exc)[:300]}"
        )

        log(
            f"{sport.upper()} fikstür keşfi başarısız: "
            f"{type(exc).__name__}"
        )

        return [], info

    results = []

    for index, item in enumerate(fixtures, start=1):
        if not isinstance(item, dict):
            log(
                f"{sport.upper()} {index}/{len(fixtures)}: "
                "Geçersiz fikstür kaydı atlandı."
            )
            continue

        fixture = item.get("fixture")
        raw_match = item.get("raw")

        if not isinstance(fixture, dict):
            log(
                f"{sport.upper()} {index}/{len(fixtures)}: "
                "Fikstür bilgisi geçersiz, kayıt atlandı."
            )
            continue

        if not isinstance(raw_match, dict):
            result = {
                "fixture": fixture,
                "quality": 0,
                "quality_notes": [
                    "Ham maç verisi geçersiz."
                ],
                "quality_breakdown": {},
                "history": {},
                "model": None,
                "monte_carlo": None,
                "stress_test": None,
                "bootstrap": None,
                "advanced_models": None,
                "decision": "ANALİZ HATASI",
                "limitations": [
                    "Ham maç verisi sözlük biçiminde değil."
                ],
            }

        else:
            try:
                result = analyze_match(
                    client,
                    raw_match,
                    sport,
                    cache,
                )

                if not isinstance(result, dict):
                    raise TypeError(
                        "Maç analizi sözlük döndürmedi."
                    )

                if not isinstance(result.get("fixture"), dict):
                    raise ValueError(
                        "Analiz sonucunda fikstür bilgisi eksik."
                    )

                if not isinstance(result.get("decision"), str):
                    raise ValueError(
                        "Analiz karar bilgisi geçersiz."
                    )

            except Exception as exc:
                result = {
                    "fixture": fixture,
                    "quality": 0,
                    "quality_notes": [
                        "Analiz sırasında hata oluştu."
                    ],
                    "quality_breakdown": {},
                    "history": {},
                    "model": None,
                    "monte_carlo": None,
                    "stress_test": None,
                    "bootstrap": None,
                    "advanced_models": None,
                    "decision": "ANALİZ HATASI",
                    "limitations": [
                        (
                            f"{type(exc).__name__}: "
                            f"{str(exc)[:300]}"
                        )
                    ],
                }

        # Her fikstür sonucu yalnızca bir kez eklenir.
        results.append(result)

        # Loglama hatası analiz sonucunu değiştirmemelidir.
        try:
            result_fixture = result.get("fixture", {})

            home_name = result_fixture.get(
                "home_name",
                fixture.get("home_name", "Bilinmiyor"),
            )

            away_name = result_fixture.get(
                "away_name",
                fixture.get("away_name", "Bilinmiyor"),
            )

            decision = result.get(
                "decision",
                "BİLİNMİYOR",
            )

            quality = result.get("quality", 0)

            log(
                f"{sport.upper()} {index}/{len(fixtures)}: "
                f"{home_name} - {away_name} | "
                f"{decision} | "
                f"{quality}/100"
            )

        except Exception:
            pass

    return results, info



# ============================================================
# MAIN
# ============================================================




def main() -> int:
    """Analiz motorunun tüm çalışma sürecini yönetir."""

    try:
        REPORTS_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )
    except OSError as exc:
        log(
            "Rapor klasörü oluşturulamadı: "
            f"{type(exc).__name__}"
        )
        return 1

    log(
        f"QUANTITATIVE RISK ENGINE V{ENGINE_VERSION} başladı."
    )

    log(
        f"Monte Carlo={MONTE_CARLO_RUNS:,} | "
        f"Stres={STRESS_RUNS:,} | "
        f"Bootstrap={BOOTSTRAP_RUNS:,} | "
        f"Kalite eşiği={MIN_DATA_QUALITY}"
    )

    prompt = load_prompt()
    discovery = {}

    try:
        with SportScoreClient() as client:
            football_results, football_info = run_sport(
                client,
                "football",
            )

            basketball_results, basketball_info = run_sport(
                client,
                "basketball",
            )

    except Exception as exc:
        log(
            "Spor veri kaynağı başlatılamadı: "
            f"{type(exc).__name__}: {str(exc)[:300]}"
        )
        return 1

    discovery["football"] = football_info
    discovery["basketball"] = basketball_info

    all_results = (
        football_results + basketball_results
    )

    # İstatistiksel rapor oluşturma.
    try:
        statistical_report = build_report(
            football_results,
            basketball_results,
            discovery,
        )

        if (
            not isinstance(statistical_report, str)
            or not statistical_report.strip()
        ):
            raise ValueError(
                "İstatistiksel rapor boş veya geçersiz."
            )

    except Exception as exc:
        log(
            "İstatistiksel rapor oluşturulamadı: "
            f"{type(exc).__name__}"
        )

        statistical_report = (
            f"# QUANTITATIVE RISK ENGINE V{ENGINE_VERSION}\n\n"
            "İstatistiksel rapor oluşturulamadı.\n\n"
            f"Hata: {type(exc).__name__}\n"
            f"Futbol fikstürü: {len(football_results)}\n"
            f"Basketbol fikstürü: {len(basketball_results)}\n"
        )

    # AI değerlendirme girdisini oluştur.
    try:
        ai_brief = build_ai_brief(
            football_results,
            basketball_results,
        )

        if (
            not isinstance(ai_brief, str)
            or not ai_brief.strip()
        ):
            raise ValueError(
                "AI değerlendirme girdisi boş."
            )

    except Exception as exc:
        log(
            "AI değerlendirme girdisi oluşturulamadı: "
            f"{type(exc).__name__}"
        )
        ai_brief = None

    # Gemini değerlendirmesi.
    gemini_report = None

    if ai_brief:
        try:
            gemini_report = call_gemini(
                ai_brief,
                prompt,
            )
        except Exception as exc:
            log(
                "Gemini beklenmeyen hata: "
                f"{type(exc).__name__}"
            )

    # OpenRouter ikincil değerlendirmesi.
    openrouter_report = None

    if ai_brief:
        try:
            openrouter_report = call_openrouter(
                ai_brief,
                gemini_report,
                prompt,
            )
        except Exception as exc:
            log(
                "OpenRouter beklenmeyen hata: "
                f"{type(exc).__name__}"
            )

    # Nihai raporu oluştur.
    final_report = "\n".join([
        statistical_report,
        "",
        "## GEMINI DEĞERLENDİRMESİ",
        "",
        gemini_report or "Gemini yanıtı alınamadı.",
        "",
        "## OPENROUTER İKİNCİL ELEŞTİRİ",
        "",
        (
            openrouter_report
            or "OpenRouter yanıtı alınamadı."
        ),
        "",
    ])

    timestamp = utc_now().strftime(
        "%Y-%m-%d_%H-%M-%S"
    )

    report_path = (
        REPORTS_DIR / f"analysis_{timestamp}.md"
    )

    latest_path = REPORTS_DIR / "latest.md"

    # İki rapor dosyası birbirinden bağımsız kaydedilir.
    report_saved = False
    latest_saved = False

    try:
        report_path.write_text(
            final_report,
            encoding="utf-8",
        )
        report_saved = True

    except OSError as exc:
        log(
            "Tarihli rapor kaydedilemedi: "
            f"{type(exc).__name__}"
        )

    try:
        latest_path.write_text(
            final_report,
            encoding="utf-8",
        )
        latest_saved = True

    except OSError as exc:
        log(
            "Güncel rapor kaydedilemedi: "
            f"{type(exc).__name__}"
        )

    # Tahmin kayıt işlemi.
    try:
        saved_predictions = save_predictions(
            all_results
        )

        if (
            not isinstance(saved_predictions, int)
            or isinstance(saved_predictions, bool)
            or saved_predictions < 0
        ):
            raise ValueError(
                "Tahmin kayıt sayısı geçersiz."
            )

    except Exception as exc:
        log(
            "Tahmin kayıt işlemi başarısız: "
            f"{type(exc).__name__}"
        )
        saved_predictions = 0

    # Kalıcı hafıza güncellemesi.
    try:
        update_memory(
            football_count=len(football_results),
            basketball_count=len(basketball_results),
            prediction_count=saved_predictions,
        )

    except Exception as exc:
        log(
            "Kalıcı hafıza güncellenemedi: "
            f"{type(exc).__name__}"
        )

    # Telegram bildirimi.
    telegram_sent = False

    try:
        telegram_message = build_telegram_summary(
            football_results,
            basketball_results,
            saved_predictions,
        )

        telegram_sent = send_telegram(
            telegram_message
        )

    except Exception as exc:
        log(
            "Telegram bildirim süreci başarısız: "
            f"{type(exc).__name__}"
        )

    # Çalışma özeti.
    log(
        f"Tarihli rapor kaydedildi: {report_saved}"
    )

    log(
        f"Güncel rapor kaydedildi: {latest_saved}"
    )

    log(
        f"Toplam maç: {len(all_results)}"
    )

    log(
        f"Yeni tahmin kaydı: {saved_predictions}"
    )

    log(
        f"Gemini yanıtı: {gemini_report is not None}"
    )

    log(
        f"OpenRouter yanıtı: {openrouter_report is not None}"
    )

    log(
        f"Telegram gönderildi: {telegram_sent}"
    )

    # İki veri kaynağı da başarısızsa süreç başarısızdır.
    both_sources_failed = (
        bool(football_info.get("error"))
        and bool(basketball_info.get("error"))
    )

    if both_sources_failed:
        log(
            "İki spor dalında da veri kaynağı başarısız."
        )
        return 1

    # Simülasyon sonuçlarını veri kalitesinden bağımsız
    # olarak yanlış sınıflandırmadan doğrula.
    successful_analyses = 0
    skipped_low_quality = 0
    invalid_simulation_results = 0
    eligible_analyses = 0

    for item in all_results:
        if not isinstance(item, dict):
            invalid_simulation_results += 1
            continue

        quality = item.get("quality")
        decision = item.get("decision")

        # Veri kalitesi eşiğinin altında kaldığı için
        # bilinçli olarak çalıştırılmayan simülasyonlar
        # başarısız simülasyon sayılmaz.
        if (
            isinstance(quality, (int, float))
            and not isinstance(quality, bool)
            and math.isfinite(quality)
            and quality < MIN_DATA_QUALITY
            and decision == "VERİ KALİTESİ YETERSİZ"
        ):
            skipped_low_quality += 1
            continue

        # Eşiği geçen veya başka nedenle analiz edilmesi
        # gereken maçların simülasyonları doğrulanır.
        eligible_analyses += 1

        monte_carlo = item.get("monte_carlo")
        stress_test = item.get("stress_test")
        bootstrap = item.get("bootstrap")

        if not all(
            isinstance(result, dict)
            for result in (
                monte_carlo,
                stress_test,
                bootstrap,
            )
        ):
            invalid_simulation_results += 1
            continue

        monte_carlo_runs = monte_carlo.get("runs")
        stress_runs = stress_test.get("runs")
        bootstrap_runs = bootstrap.get("runs")

        monte_carlo_valid = (
            type(monte_carlo_runs) is int
            and monte_carlo_runs == MONTE_CARLO_RUNS
        )

        stress_valid = (
            type(stress_runs) is int
            and stress_runs == STRESS_RUNS
        )

        bootstrap_valid = (
            type(bootstrap_runs) is int
            and bootstrap_runs == BOOTSTRAP_RUNS
        )

        if (
            monte_carlo_valid
            and stress_valid
            and bootstrap_valid
        ):
            successful_analyses += 1
        else:
            invalid_simulation_results += 1

    log(
        f"Doğrulanan Monte Carlo hedefi: "
        f"{MONTE_CARLO_RUNS:,}"
    )

    log(
        f"Doğrulanan stres testi hedefi: "
        f"{STRESS_RUNS:,}"
    )

    log(
        f"Doğrulanan bootstrap hedefi: "
        f"{BOOTSTRAP_RUNS:,}"
    )

    log(
        f"Simülasyon için uygun maç: "
        f"{eligible_analyses}"
    )

    log(
        f"Veri kalitesi nedeniyle atlanan maç: "
        f"{skipped_low_quality}"
    )

    log(
        f"Tamamlanan simülasyon analizleri: "
        f"{successful_analyses}"
    )

    log(
        f"Geçersiz veya eksik simülasyon sonuçları: "
        f"{invalid_simulation_results}"
    )

    # Uygun maç bulunduğu halde hiçbir simülasyon
    # hedefi doğrulanamıyorsa çalışma başarısızdır.
    if (
        eligible_analyses > 0
        and successful_analyses == 0
    ):
        log(
            "Simülasyon için uygun maçlar bulundu "
            "ancak hiçbir maçta üç simülasyonun "
            "hedef çalıştırma sayısı doğrulanamadı."
        )
        return 1

    # Uygun maçlarda simülasyon hatası varsa
    # çalışma başarısız kabul edilir.
    if invalid_simulation_results > 0:
        log(
            "Geçersiz veya eksik simülasyon sonuçları "
            "tespit edildi."
        )
        return 1

    if not report_saved and not latest_saved:
        log(
            "Analiz tamamlandı ancak hiçbir rapor "
            "dosyası kaydedilemedi."
        )
        return 1

    log(
        "İstatistiksel analiz süreci tamamlandı."
    )

    return 0


    # Simülasyonların gerçek çalıştırma sayıları doğrulanır.
    successful_analyses = 0

    invalid_simulation_results = 0

    for item in all_results:
        if not isinstance(item, dict):
            invalid_simulation_results += 1
            continue

        monte_carlo = item.get("monte_carlo")
        stress_test = item.get("stress_test")
        bootstrap = item.get("bootstrap")

        if not all(
            isinstance(result, dict)
            for result in (
                monte_carlo,
                stress_test,
                bootstrap,
            )
        ):
            invalid_simulation_results += 1
            continue

        monte_carlo_runs = monte_carlo.get("runs")
        stress_runs = stress_test.get("runs")
        bootstrap_runs = bootstrap.get("runs")

        monte_carlo_valid = (
            type(monte_carlo_runs) is int
            and monte_carlo_runs == MONTE_CARLO_RUNS
        )

        stress_valid = (
            type(stress_runs) is int
            and stress_runs == STRESS_RUNS
        )

        bootstrap_valid = (
            type(bootstrap_runs) is int
            and bootstrap_runs == BOOTSTRAP_RUNS
        )

        if (
            monte_carlo_valid
            and stress_valid
            and bootstrap_valid
        ):
            successful_analyses += 1
        else:
            invalid_simulation_results += 1

    log(
        f"Doğrulanan Monte Carlo hedefi: "
        f"{MONTE_CARLO_RUNS:,}"
    )

    log(
        f"Doğrulanan stres testi hedefi: "
        f"{STRESS_RUNS:,}"
    )

    log(
        f"Doğrulanan bootstrap hedefi: "
        f"{BOOTSTRAP_RUNS:,}"
    )

    log(
        f"Tamamlanan simülasyon analizleri: "
        f"{successful_analyses}"
    )

    log(
        f"Geçersiz veya eksik simülasyon sonuçları: "
        f"{invalid_simulation_results}"
    )

    if successful_analyses == 0:
        log(
            "Hiçbir maçta üç simülasyonun da "
            "hedef çalıştırma sayısı doğrulanamadı."
        )
        return 1

    if not report_saved and not latest_saved:
        log(
            "Analiz tamamlandı ancak hiçbir rapor "
            "dosyası kaydedilemedi."
        )
        return 1

    log(
        "İstatistiksel analiz süreci tamamlandı."
    )

    return 0




if __name__ == "__main__":
    try:
        raise SystemExit(main())

    except KeyboardInterrupt:
        log(
            "Program kullanıcı tarafından durduruldu."
        )

        raise SystemExit(130)

    except Exception as exc:
        log(
            f"Kritik sistem hatası: "
            f"{type(exc).__name__}: {str(exc)[:500]}"
        )

        raise SystemExit(1)
