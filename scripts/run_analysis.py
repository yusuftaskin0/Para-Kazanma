
from __future__ import annotations

import hashlib
import json
import logging
import math
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import numpy as np
import requests

from sportscore_client import SportScoreClient, SportScoreError


# ============================================================
# QUANTITATIVE RISK ENGINE V7.1
# FULL REPLACEMENT - run_analysis.py
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
REPORTS_DIR = ROOT / "reports"

MEMORY_FILE = ROOT / "memory.json"
PREDICTIONS_FILE = ROOT / "predictions.jsonl"
PROMPT_FILE = SCRIPTS_DIR / "prompt.md"

ENGINE_VERSION = "7.1"

MONTE_CARLO_RUNS = 500_000
STRESS_RUNS = 250_000
BOOTSTRAP_RUNS = 50_000

MIN_DATA_QUALITY = 80

REQUEST_TIMEOUT = 35
MAX_TELEGRAM_LENGTH = 3900

# Başlangıç maç listesindeki takımlardan keşfedilecek
# takım sayısı. Altı maçlık analiz sınırı yoktur.
MAX_SEED_TEAMS = int(os.getenv("MAX_SEED_TEAMS", "100"))

# SportScore takım endpoint'i tek çağrıda en fazla 30 maç.
TEAM_HISTORY_LIMIT = 30

# Eski ve yeni tarihli veriler karışmasın.
MAX_HISTORY_AGE_DAYS = 365

RANDOM_SEED = int(os.getenv("ENGINE_RANDOM_SEED", "731"))
rng = np.random.default_rng(RANDOM_SEED)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
).strip()

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openrouter/free"
).strip()

HTTP = requests.Session()
HTTP.headers.update({
    "User-Agent": "QuantitativeRiskEngine/7.1",
    "Accept": "application/json",
})


# ============================================================
# LOGGING AND GENERAL HELPERS
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s UTC | %(levelname)s | %(message)s",
)

def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso() -> str:
    return utc_now().isoformat()


def redact_secrets(value: Any) -> str:
    text = str(value)

    for secret in (
        GEMINI_API_KEY,
        OPENROUTER_API_KEY,
        TELEGRAM_BOT_TOKEN,
    ):
        if secret:
            text = text.replace(secret, "[REDACTED]")

    text = re.sub(
        r"(key=)[^&\s]+",
        r"\1[REDACTED]",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r"Bearer\s+\S+",
        "Bearer [REDACTED]",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r"/bot[^/]+/",
        "/bot[REDACTED]/",
        text,
    )
    return text[:2000]


def log(message: Any) -> None:
    logging.info(redact_secrets(message))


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


def safe_text(value: Any, default: str = "Bilinmiyor") -> str:
    if value is None:
        return default

    if isinstance(value, dict):
        for key in (
            "name", "team_name", "title",
            "display_name", "short_name", "label",
        ):
            if value.get(key) is not None:
                return str(value[key]).strip()
        return default

    result = str(value).strip()
    return result if result else default


def normalize_name(value: Any) -> str:
    text = safe_text(value, "").lower()

    replacements = {
        "ı": "i", "ğ": "g", "ü": "u",
        "ş": "s", "ö": "o", "ç": "c",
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


def safe_json_load(path: Path, default: Any) -> Any:
    if not path.exists():
        return default

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return default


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
            "Verileri yorumla. Eksik veri uydurma. "
            "Python sonuçlarını değiştirme. "
            "Veri kalitesi 80 altındaki maçları önerme."
        )


# ============================================================
# MATCH DATA NORMALIZATION
# ============================================================

HOME_KEYS = (
    "home", "home_team", "homeTeam",
    "home_participant", "homeParticipant",
)

AWAY_KEYS = (
    "away", "away_team", "awayTeam",
    "away_participant", "awayParticipant",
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
    "finished", "ended", "complete", "completed",
    "ft", "aet", "final", "after overtime",
    "after penalties",
}

LIVE_STATUSES = {
    "live", "in progress", "in_progress",
    "playing", "1h", "2h", "ht",
    "q1", "q2", "q3", "q4", "ot",
    "halftime",
}


def is_finished(match: dict) -> bool:
    return match_status(match) in FINISHED_STATUSES


def is_live(match: dict) -> bool:
    return match_status(match) in LIVE_STATUSES


def kickoff_time(match: dict) -> Optional[datetime]:
    for key in (
        "time", "date", "start_time", "startTime",
        "kickoff", "kickoff_time", "scheduled_at",
    ):
        result = parse_datetime(match.get(key))
        if result is not None:
            return result
    return None


def competition_name(match: dict) -> str:
    for key in (
        "competition", "league", "tournament",
        "competition_name",
    ):
        if match.get(key):
            return safe_text(match[key])
    return "Bilinmiyor"


def real_match_id(match: dict) -> Optional[str]:
    for key in ("id", "match_id", "matchId", "fixture_id"):
        value = match.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return None


def extract_match_nodes(payload: Any) -> list[dict]:
    """
    SportScore yanıtındaki maç nesnelerini bulur.
    Sadece iki tarafı da tanımlı maçları döndürür.
    """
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
# FIXTURE DISCOVERY AND TEAM HISTORY
# ============================================================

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
            f"Takım verisi alınamadı ({slug}): "
            f"{type(exc).__name__}"
        )
        cache[key] = None
        return None


def discover_upcoming_fixtures(
    client: SportScoreClient,
    sport: str,
    cache: dict,
) -> tuple[list[dict], int, int]:
    """
    SportScore matches endpoint'inden başlangıç takımları
    bulunur. Bu takımların takım fikstürleri taranır.

    Bu yöntem bütün dünyadaki liglerin eksiksiz fikstürünü
    garanti etmez. Kapsam raporda açıkça belirtilir.
    """

    log(f"{sport.upper()}: başlangıç maçları alınıyor.")

    seed_matches = client.get_matches(
        sport=sport,
        limit=50,
    )

    teams = {}

    for match in seed_matches:
        for side in ("home", "away"):
            slug = team_slug(match, side)

            if not slug:
                continue

            teams.setdefault(
                slug,
                {
                    "name": team_name(match, side),
                    "slug": slug,
                    "id": team_id(match, side),
                },
            )

    team_items = list(teams.values())[:MAX_SEED_TEAMS]

    log(
        f"{sport.upper()}: "
        f"{len(team_items)} takımın fikstürü taranacak."
    )

    now = utc_now()
    fixtures = {}

    for index, team in enumerate(team_items, start=1):
        response = get_team_schedule(
            client,
            sport,
            team["slug"],
            cache,
        )

        if response is None:
            continue

        for match in extract_match_nodes(response):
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

            fixtures[fixture["id"]] = {
                "raw": match,
                "fixture": fixture,
            }

        if index % 10 == 0:
            log(
                f"{sport.upper()}: "
                f"{index}/{len(team_items)} takım tarandı."
            )

    results = list(fixtures.values())
    results.sort(
        key=lambda item: (
            item["fixture"]["kickoff"]
            or datetime.max.replace(tzinfo=timezone.utc)
        )
    )

    log(
        f"{sport.upper()}: "
        f"{len(results)} yaklaşan maç keşfedildi."
    )

    return results, len(seed_matches), len(team_items)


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

        home_slug = normalize_name(team_slug(match, "home") or "")
        away_slug = normalize_name(team_slug(match, "away") or "")

        home_id = str(team_id(match, "home") or "")
        away_id = str(team_id(match, "away") or "")

        home_match = (
            (bool(normalized_name) and home_name == normalized_name)
            or (bool(normalized_slug) and home_slug == normalized_slug)
            or (bool(normalized_id) and home_id == normalized_id)
        )

        away_match = (
            (bool(normalized_name) and away_name == normalized_name)
            or (bool(normalized_slug) and away_slug == normalized_slug)
            or (bool(normalized_id) and away_id == normalized_id)
        )

        # Her iki tarafın eşleşmesi veya hiçbir tarafın
        # eşleşmemesi belirsiz kayıt kabul edilir.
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


# ============================================================
# TEAM STATISTICS
# ============================================================

def weighted_mean(values: list[float]) -> Optional[float]:
    if not values:
        return None

    array = np.asarray(values, dtype=float)

    # Liste en yeni maçtan eskiye sıralanır.
    weights = np.power(0.90, np.arange(array.size))

    return float(np.average(array, weights=weights))


def summarize_history(history: list[dict]) -> dict:
    scored = [float(x["scored"]) for x in history]
    conceded = [float(x["conceded"]) for x in history]
    dates = [x["date"] for x in history if x.get("date")]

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
    """
    Puanlama:
      Fixture integrity: 25
      History sample: 30
      Freshness: 15
      Statistical integrity: 20
      Independent verification: 10

    İkinci bağımsız kaynak yoksa son kriter sıfırdır.
    """

    score = 0
    notes = []
    breakdown = {}

    fixture_score = 0

    if fixture.get("real_id"):
        fixture_score += 8
    else:
        notes.append("Gerçek API maç kimliği eksik.")

    if fixture.get("kickoff"):
        fixture_score += 7
    else:
        notes.append("Maç başlangıç zamanı eksik.")

    if fixture.get("status"):
        fixture_score += 5
    else:
        notes.append("Maç durumu alanı eksik.")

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
            notes.append(f"{label} geçmiş maç tarihi bulunamadı.")
            continue

        age = (now - latest).days

        if 0 <= age <= 60:
            freshness_score += 7.5
        elif 61 <= age <= 120:
            freshness_score += 4
        else:
            notes.append(
                f"{label} geçmiş verisi eski: {age} gün."
            )

    freshness_score = int(freshness_score)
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
            notes.append(f"{label} ortalamaları eksik.")

        if (
            stats["scored_std"] is not None
            and stats["conceded_std"] is not None
        ):
            statistics_score += 5
        else:
            notes.append(f"{label} standart sapmaları eksik.")

    breakdown["statistical_integrity"] = statistics_score
    score += statistics_score

    breakdown["independent_verification"] = 0
    notes.append(
        "Bağımsız ikinci veri kaynağı yok; "
        "doğrulama puanı verilmedi."
    )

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

    if any(x is None for x in values):
        raise ValueError("Futbol ortalamaları eksik.")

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
    home = rng.poisson(home_lambda, MONTE_CARLO_RUNS)
    away = rng.poisson(away_lambda, MONTE_CARLO_RUNS)
    total = home + away

    return {
        "home_win": float(np.mean(home > away)),
        "draw": float(np.mean(home == away)),
        "away_win": float(np.mean(home < away)),
        "btts": float(np.mean((home > 0) & (away > 0))),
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
    home_factor = rng.uniform(0.85, 1.15, STRESS_RUNS)
    away_factor = rng.uniform(0.85, 1.15, STRESS_RUNS)

    home = rng.poisson(
        np.maximum(0.05, home_lambda * home_factor)
    )
    away = rng.poisson(
        np.maximum(0.05, away_lambda * away_factor)
    )

    return {
        "home_win": float(np.mean(home > away)),
        "draw": float(np.mean(home == away)),
        "away_win": float(np.mean(home < away)),
    }


def football_bootstrap(home: dict, away: dict) -> dict:
    arrays = (
        home["scored"],
        home["conceded"],
        away["scored"],
        away["conceded"],
    )

    if any(len(x) < 3 for x in arrays):
        raise ValueError("Bootstrap için en az 3 gözlem gerekli.")

    hs, hc, aws, awc = arrays

    sampled_hs = rng.choice(
        hs, size=(BOOTSTRAP_RUNS, len(hs)), replace=True
    ).mean(axis=1)

    sampled_hc = rng.choice(
        hc, size=(BOOTSTRAP_RUNS, len(hc)), replace=True
    ).mean(axis=1)

    sampled_aws = rng.choice(
        aws, size=(BOOTSTRAP_RUNS, len(aws)), replace=True
    ).mean(axis=1)

    sampled_awc = rng.choice(
        awc, size=(BOOTSTRAP_RUNS, len(awc)), replace=True
    ).mean(axis=1)

    home_lambda = np.sqrt(
        np.maximum(0.05, sampled_hs)
        * np.maximum(0.05, sampled_awc)
    ) * 1.08

    away_lambda = np.sqrt(
        np.maximum(0.05, sampled_aws)
        * np.maximum(0.05, sampled_hc)
    ) / 1.08

    home_goals = rng.poisson(np.clip(home_lambda, 0.10, 5.0))
    away_goals = rng.poisson(np.clip(away_lambda, 0.10, 5.0))

    return {
        "home_win": float(np.mean(home_goals > away_goals)),
        "draw": float(np.mean(home_goals == away_goals)),
        "away_win": float(np.mean(home_goals < away_goals)),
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

    if any(x is None for x in values):
        raise ValueError("Basketbol ortalamaları eksik.")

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

    return {
        "home_win_regulation": float(np.mean(home > away)),
        "away_win_regulation": float(np.mean(away > home)),
        "tie_regulation": float(np.mean(home == away)),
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
    home_factor = rng.uniform(0.90, 1.10, STRESS_RUNS)
    away_factor = rng.uniform(0.90, 1.10, STRESS_RUNS)

    home = rng.normal(
        home_expected * home_factor,
        max(5.0, home_sd),
    )

    away = rng.normal(
        away_expected * away_factor,
        max(5.0, away_sd),
    )

    return {
        "home_win": float(np.mean(home > away)),
        "away_win": float(np.mean(away > home)),
    }


def basketball_bootstrap(home: dict, away: dict) -> dict:
    arrays = (
        home["scored"],
        home["conceded"],
        away["scored"],
        away["conceded"],
    )

    if any(len(x) < 3 for x in arrays):
        raise ValueError("Basketbol bootstrap için 3 gözlem gerekli.")

    hs, hc, aws, awc = arrays

    sampled_hs = rng.choice(
        hs, size=(BOOTSTRAP_RUNS, len(hs)), replace=True
    ).mean(axis=1)

    sampled_hc = rng.choice(
        hc, size=(BOOTSTRAP_RUNS, len(hc)), replace=True
    ).mean(axis=1)

    sampled_aws = rng.choice(
        aws, size=(BOOTSTRAP_RUNS, len(aws)), replace=True
    ).mean(axis=1)

    sampled_awc = rng.choice(
        awc, size=(BOOTSTRAP_RUNS, len(awc)), replace=True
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

    return {
        "home_win": float(np.mean(simulated_home > simulated_away)),
        "away_win": float(np.mean(simulated_away > simulated_home)),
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
        "decision": "ANALİZ DIŞI",
        "limitations": [],
    }

    if quality < MIN_DATA_QUALITY:
        result["decision"] = "VERİ KALİTESİ YETERSİZ"
        result["limitations"].append(
            f"Veri kalitesi {quality}/100. "
            f"Gerekli eşik {MIN_DATA_QUALITY}/100."
        )
        return result

    if sport == "football":
        home_lambda, away_lambda = football_expected_goals(
            home, away
        )

        mc = football_monte_carlo(
            home_lambda,
            away_lambda,
        )

        stress = football_stress_test(
            home_lambda,
            away_lambda,
        )

        bootstrap = football_bootstrap(home, away)

        result["model"] = {
            "type": "Temel Poisson",
            "home_expected_goals": home_lambda,
            "away_expected_goals": away_lambda,
        }

        result["limitations"].extend([
            "Dixon-Coles uygulanmadı.",
            "xG/xGA kullanılmadı.",
            "Rakip gücü ve lig ortalaması düzeltmesi yapılmadı.",
            "Hakem, kadro ve sakatlık verileri kullanılmadı.",
            "Ev/deplasman ayrımlı geçmiş model kullanılmadı.",
            "Bağımsız ikinci veri kaynağı kullanılmadı.",
        ])

    elif sport == "basketball":
        home_expected, away_expected = basketball_expected_points(
            home, away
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

        bootstrap = basketball_bootstrap(home, away)

        result["model"] = {
            "type": "Temel basketbol skor dağılımı",
            "home_expected_points": home_expected,
            "away_expected_points": away_expected,
            "home_score_sd": home_sd,
            "away_score_sd": away_sd,
        }

        result["limitations"].extend([
            "Pace verisi kullanılmadı.",
            "Hücum ve savunma rating verisi kullanılmadı.",
            "Oyuncu rotasyonu ve sakatlıklar kullanılmadı.",
            "Dinlenme ve back-to-back verileri kullanılmadı.",
            "Uzatma süresi ayrıca modellenmedi.",
            "Bağımsız ikinci veri kaynağı kullanılmadı.",
        ])

    else:
        raise ValueError(f"Desteklenmeyen spor: {sport}")

    result["monte_carlo"] = {
        "runs": MONTE_CARLO_RUNS,
        **mc,
    }

    result["stress_test"] = {
        "runs": STRESS_RUNS,
        **stress,
    }

    result["bootstrap"] = {
        "runs": BOOTSTRAP_RUNS,
        **bootstrap,
    }

    result["decision"] = "İSTATİSTİKSEL TAHMİN HAZIR"
    return result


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
5. Veri kalitesi 80 altındaki maçı önerme.
6. Kullanıcı oran sağlamadıysa EV hesaplama.
7. Tahmin olasılığı ile bahis önerisini ayır.
8. Model sınırlamalarını açıkça belirt.
9. SportScore keşif kapsamının sınırlı olduğunu belirt.
10. Kesin kazanç garantisi verme.

PYTHON RAPORU:
{statistical_report}
"""

    payload = {
        "contents": [{
            "parts": [{"text": instruction}]
        }],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 5000,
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

    except requests.RequestException as exc:
        log(f"Gemini bağlantı hatası: {type(exc).__name__}")
    except (ValueError, KeyError, TypeError) as exc:
        log(f"Gemini yanıt hatası: {type(exc).__name__}")

    return None


# ============================================================
# OPENROUTER CRITIC
# ============================================================

def call_openrouter(
    statistical_report: str,
    gemini_report: Optional[str],
    prompt: str,
) -> Optional[str]:
    if not OPENROUTER_API_KEY:
        log("OpenRouter API anahtarı tanımlı değil.")
        return None

    critic_prompt = f"""
Sen QUANTITATIVE RISK ENGINE sisteminin eleştiri katmanısın.

Python hesaplamalarını yeniden yapma veya değiştirme.
Gemini görüşünü bağımsız istatistiksel doğrulama sayma.
Veri uydurma, oran üretme, EV hesaplanmadıysa kârlılık iddiası kurma.
Veri kalitesi 80 altındaki maçı destekleme.
Gerçekten çalıştırılmayan simülasyonları yapılmış gibi gösterme.

SİSTEM PROMPT'U:
{prompt}

PYTHON RAPORU:
{statistical_report}

GEMINI RAPORU:
{gemini_report or "Gemini yanıtı alınamadı."}

Şunları değerlendir:
1. Kritik hata ve tutarsızlıklar.
2. Model sınırlamaları.
3. Veri kalitesi sorunları.
4. Gemini yorumundaki aşırı iddialar.
5. Python raporuyla uyuşmayan noktalar.
6. Genel güvenilirlik.
"""

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [{
            "role": "user",
            "content": critic_prompt,
        }],
        "temperature": 0.2,
        "max_tokens": 4000,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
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
        choices = data.get("choices", [])

        if not choices:
            return None

        content = (
            choices[0]
            .get("message", {})
            .get("content")
        )

        if isinstance(content, list):
            content = "\n".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict)
            )

        return content.strip() if isinstance(content, str) else None

    except requests.RequestException as exc:
        log(f"OpenRouter bağlantı hatası: {type(exc).__name__}")
    except (ValueError, KeyError, TypeError) as exc:
        log(f"OpenRouter yanıt hatası: {type(exc).__name__}")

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
    fixture = result["fixture"]

    lines = [
        f"## {fixture['home_name']} - {fixture['away_name']}",
        "",
        f"- Spor: {fixture['sport']}",
        f"- Organizasyon: {fixture['competition']}",
        f"- Başlangıç: {fixture['kickoff']}",
        f"- Durum: {fixture['status'] or 'Bilinmiyor'}",
        f"- Gerçek maç kimliği: {fixture['real_id'] or 'Yok'}",
        f"- Veri kalitesi: {result['quality']}/100",
        f"- Karar: {result['decision']}",
        f"- Ev sahibi geçmiş maç: "
        f"{result['history'].get('home_matches', 0)}",
        f"- Deplasman geçmiş maç: "
        f"{result['history'].get('away_matches', 0)}",
    ]

    if result.get("quality_breakdown"):
        lines.extend(["", "### Veri kalite dağılımı"])
        for key, value in result["quality_breakdown"].items():
            lines.append(f"- {key}: {value}")

    model = result.get("model")

    if model:
        lines.extend([
            "",
            f"### Model: {model['type']}",
        ])

        for key, value in model.items():
            if key == "type":
                continue
            lines.append(f"- {key}: {value:.3f}")

    for section, title in (
        ("monte_carlo", "Monte Carlo"),
        ("stress_test", "Stres testi"),
        ("bootstrap", "Bootstrap"),
    ):
        data = result.get(section)

        if not data:
            continue

        lines.extend([
            "",
            f"### {title} ({data['runs']:,} tekrar)",
        ])

        for key, value in data.items():
            if key == "runs":
                continue

            if key.endswith("_mean"):
                lines.append(f"- {key}: {value:.2f}")
            else:
                lines.append(f"- {key}: {percentage(value)}")

    if result.get("quality_notes"):
        lines.extend(["", "### Veri kalite uyarıları"])
        lines.extend(
            f"- {note}" for note in result["quality_notes"]
        )

    if result.get("limitations"):
        lines.extend(["", "### Model sınırlamaları"])
        lines.extend(
            f"- {item}" for item in result["limitations"]
        )

    lines.extend([
        "",
        "**Bahis kararı:** Kullanıcı Misli oranı sağlamadığı "
        "için EV ve değer bahsi hesaplanmadı.",
        "",
        "---",
        "",
    ])

    return "\n".join(lines)


def build_report(
    football_results: list[dict],
    basketball_results: list[dict],
    discovery: dict,
) -> str:
    lines = [
        "# QUANTITATIVE RISK ENGINE V7.1",
        "",
        f"Rapor zamanı: {utc_iso()}",
        "",
        "## Sistem ayarları",
        "",
        f"- Monte Carlo hedefi: {MONTE_CARLO_RUNS:,}",
        f"- Stres testi hedefi: {STRESS_RUNS:,}",
        f"- Bootstrap hedefi: {BOOTSTRAP_RUNS:,}",
        f"- Minimum veri kalitesi: {MIN_DATA_QUALITY}/100",
        "- Veri kaynağı: SportScore",
        "- Bağımsız kaynak doğrulaması: Yapılmadı",
        "- Kullanıcı oranı: Sağlanmadı",
        "",
        "## Fikstür keşfi",
        "",
        "Başlangıç maç listesindeki takımların takım fikstürleri "
        "taranmıştır. Bu yöntem tüm dünyadaki tüm liglerin "
        "eksiksiz listesini garanti etmez.",
        "",
    ]

    for sport, info in discovery.items():
        lines.extend([
            f"### {sport.upper()}",
            f"- Başlangıç maç sayısı: {info['seed_matches']}",
            f"- Taranan takım sayısı: {info['teams_scanned']}",
            f"- Bulunan yaklaşan maç: {info['upcoming_found']}",
            f"- Hata: {info['error'] or 'Yok'}",
            "",
        ])

    lines.extend(["## Futbol analizleri", ""])

    if football_results:
        lines.extend(format_match(x) for x in football_results)
    else:
        lines.extend(["Analiz edilebilir maç bulunamadı.", ""])

    lines.extend(["## Basketbol analizleri", ""])

    if basketball_results:
        lines.extend(format_match(x) for x in basketball_results)
    else:
        lines.extend(["Analiz edilebilir maç bulunamadı.", ""])

    lines.extend([
        "## Genel sistem uyarıları",
        "",
        "- Veri kalitesi 80 altındaki maçta simülasyon yapılmaz.",
        "- Tek sağlayıcı bağımsız doğrulama değildir.",
        "- Monte Carlo model doğruluğu garantisi değildir.",
        "- Bootstrap bütün model belirsizliklerini kapsamaz.",
        "- Kullanıcı oranı olmadan EV hesaplanmaz.",
        "- AI yorumları Python hesaplamalarının yerine geçmez.",
        "- Tahmin olasılıkları kesin sonuç değildir.",
        "",
        "Veri kaynağı: https://sportscore.com/",
        "",
    ])

    return "\n".join(lines)


# ============================================================
# PREDICTION HISTORY
# ============================================================

def load_existing_prediction_ids() -> set[str]:
    existing = set()

    if not PREDICTIONS_FILE.exists():
        return existing

    try:
        with PREDICTIONS_FILE.open("r", encoding="utf-8") as file:
            for line in file:
                try:
                    item = json.loads(line)
                    key = item.get("fixture_id")
                    if key:
                        existing.add(str(key))
                except json.JSONDecodeError:
                    continue
    except OSError as exc:
        log(f"Tahmin geçmişi okunamadı: {type(exc).__name__}")

    return existing


def save_predictions(results: list[dict]) -> int:
    saved = 0
    now = utc_now()
    existing = load_existing_prediction_ids()

    for result in results:
        fixture = result["fixture"]

        if result["quality"] < MIN_DATA_QUALITY:
            continue

        if result.get("monte_carlo") is None:
            continue

        if not fixture.get("real_id"):
            continue

        kickoff = parse_datetime(fixture.get("kickoff"))

        if kickoff is None or kickoff <= now:
            continue

        key = fixture["id"]

        if key in existing:
            continue

        prediction = {
            "engine_version": ENGINE_VERSION,
            "fixture_id": key,
            "real_match_id": fixture["real_id"],
            "sport": fixture["sport"],
            "home": fixture["home_name"],
            "away": fixture["away_name"],
            "competition": fixture["competition"],
            "kickoff": kickoff.isoformat(),
            "recorded_at": now.isoformat(),
            "data_quality": result["quality"],
            "quality_breakdown": result["quality_breakdown"],
            "model": result["model"],
            "monte_carlo": result["monte_carlo"],
            "stress_test": result["stress_test"],
            "bootstrap": result["bootstrap"],
            "odds": None,
            "odds_note": "Kullanıcı oran sağlamadı.",
            "result_status": "PENDING",
        }

        append_jsonl(PREDICTIONS_FILE, prediction)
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
    default = {
        "engine_version": ENGINE_VERSION,
        "runs": 0,
        "football_matches_seen": 0,
        "basketball_matches_seen": 0,
        "predictions_saved": 0,
        "last_run": None,
    }

    memory = safe_json_load(MEMORY_FILE, default)

    if not isinstance(memory, dict):
        memory = default.copy()

    def nonnegative_int(value: Any) -> int:
        try:
            return max(0, int(value))
        except (ValueError, TypeError, OverflowError):
            return 0

    memory["engine_version"] = ENGINE_VERSION
    memory["runs"] = nonnegative_int(memory.get("runs")) + 1

    memory["football_matches_seen"] = (
        nonnegative_int(memory.get("football_matches_seen"))
        + football_count
    )

    memory["basketball_matches_seen"] = (
        nonnegative_int(memory.get("basketball_matches_seen"))
        + basketball_count
    )

    memory["predictions_saved"] = (
        nonnegative_int(memory.get("predictions_saved"))
        + prediction_count
    )

    memory["last_run"] = utc_iso()
    atomic_json_save(MEMORY_FILE, memory)


# ============================================================
# TELEGRAM
# ============================================================

def split_telegram_message(message: str) -> list[str]:
    chunks = []

    while len(message) > MAX_TELEGRAM_LENGTH:
        split_at = message.rfind(
            "\n",
            0,
            MAX_TELEGRAM_LENGTH,
        )

        if split_at <= 0:
            split_at = MAX_TELEGRAM_LENGTH

        chunks.append(message[:split_at])
        message = message[split_at:].lstrip()

    if message:
        chunks.append(message)

    return chunks


def send_telegram(message: str) -> bool:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        log("Telegram bilgileri tanımlı değil.")
        return False

    url = (
        "https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    success = True

    for chunk in split_telegram_message(message):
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

            if not data.get("ok", False):
                success = False
                log("Telegram mesajı kabul etmedi.")

        except requests.RequestException as exc:
            success = False
            log(f"Telegram bağlantı hatası: {type(exc).__name__}")

        except (ValueError, TypeError):
            success = False
            log("Telegram yanıtı çözümlenemedi.")

        time.sleep(0.3)

    return success


# ============================================================
# SPORT EXECUTION
# ============================================================

def run_sport(
    client: SportScoreClient,
    sport: str,
) -> tuple[list[dict], dict]:
    cache = {}

    info = {
        "seed_matches": 0,
        "teams_scanned": 0,
        "upcoming_found": 0,
        "error": None,
    }

    try:
        fixtures, seed_count, teams_scanned = (
            discover_upcoming_fixtures(
                client,
                sport,
                cache,
            )
        )

        info["seed_matches"] = seed_count
        info["teams_scanned"] = teams_scanned
        info["upcoming_found"] = len(fixtures)

    except Exception as exc:
        info["error"] = (
            f"{type(exc).__name__}: {redact_secrets(exc)}"
        )
        log(f"{sport.upper()} fikstür keşfi başarısız.")
        return [], info

    results = []

    for index, item in enumerate(fixtures, start=1):
        try:
            result = analyze_match(
                client,
                item["raw"],
                sport,
                cache,
            )

            results.append(result)

            log(
                f"{sport.upper()} "
                f"{index}/{len(fixtures)}: "
                f"{result['fixture']['home_name']} - "
                f"{result['fixture']['away_name']} | "
                f"{result['decision']} | "
                f"{result['quality']}/100"
            )

        except Exception as exc:
            fixture = item["fixture"]

            log(
                f"Maç analiz hatası: "
                f"{fixture['home_name']} - "
                f"{fixture['away_name']} | "
                f"{type(exc).__name__}"
            )

            results.append({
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
                "decision": "ANALİZ HATASI",
                "limitations": [
                    redact_secrets(exc)
                ],
            })

    return results, info


# ============================================================
# MAIN
# ============================================================

def main() -> int:
    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    log(f"QUANTITATIVE RISK ENGINE V{ENGINE_VERSION} başladı.")

    log(
        f"Monte Carlo={MONTE_CARLO_RUNS:,} | "
        f"Stres={STRESS_RUNS:,} | "
        f"Bootstrap={BOOTSTRAP_RUNS:,} | "
        f"Kalite eşiği={MIN_DATA_QUALITY}"
    )

    prompt = load_prompt()
    discovery = {}

    football_results = []
    basketball_results = []

    with SportScoreClient() as client:
        football_results, football_info = run_sport(
            client,
            "football",
        )

        basketball_results, basketball_info = run_sport(
            client,
            "basketball",
        )

    discovery["football"] = football_info
    discovery["basketball"] = basketball_info

    all_results = football_results + basketball_results

    statistical_report = build_report(
        football_results,
        basketball_results,
        discovery,
    )

    gemini_report = call_gemini(
        statistical_report,
        prompt,
    )

    openrouter_report = call_openrouter(
        statistical_report,
        gemini_report,
        prompt,
    )

    final_report = "\n".join([
        statistical_report,
        "",
        "## GEMINI DEĞERLENDİRMESİ",
        "",
        gemini_report or "Gemini yanıtı alınamadı.",
        "",
        "## OPENROUTER İKİNCİL ELEŞTİRİ",
        "",
        openrouter_report or "OpenRouter yanıtı alınamadı.",
        "",
    ])

    timestamp = utc_now().strftime("%Y-%m-%d_%H-%M-%S")

    report_path = REPORTS_DIR / f"analysis_{timestamp}.md"
    latest_path = REPORTS_DIR / "latest.md"

    report_path.write_text(
        final_report,
        encoding="utf-8",
    )

    latest_path.write_text(
        final_report,
        encoding="utf-8",
    )

    saved_predictions = save_predictions(all_results)

    update_memory(
        football_count=len(football_results),
        basketball_count=len(basketball_results),
        prediction_count=saved_predictions,
    )

    telegram_sent = send_telegram(final_report)

    log(f"Rapor kaydedildi: {report_path.name}")
    log(f"Toplam maç: {len(all_results)}")
    log(f"Yeni tahmin kaydı: {saved_predictions}")
    log(f"Telegram gönderildi: {telegram_sent}")

    both_sources_failed = (
        bool(football_info["error"])
        and bool(basketball_info["error"])
    )

    if both_sources_failed:
        log("İki spor dalında da veri kaynağı başarısız.")
        return 1

    log("Analiz süreci tamamlandı.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())

    except KeyboardInterrupt:
        log("Program kullanıcı tarafından durduruldu.")
        raise SystemExit(130)

    except Exception as exc:
        log(
            f"Kritik sistem hatası: "
            f"{type(exc).__name__}: {redact_secrets(exc)}"
        )
        raise SystemExit(1)
