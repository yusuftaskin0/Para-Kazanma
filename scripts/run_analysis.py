
from __future__ import annotations

import hashlib
import json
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

REQUEST_TIMEOUT = 25
MAX_TELEGRAM_LENGTH = 3900

# Her spor dalında fikstür keşfi için kullanılacak
# en fazla takım sayısı.
MAX_SEED_TEAMS = 40

RANDOM_SEED = int(os.getenv("ENGINE_RANDOM_SEED", "731"))

rng = np.random.default_rng(RANDOM_SEED)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()

TELEGRAM_BOT_TOKEN = os.getenv(
    "TELEGRAM_BOT_TOKEN", ""
).strip()

TELEGRAM_CHAT_ID = os.getenv(
    "TELEGRAM_CHAT_ID", ""
).strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL", "gemini-2.5-flash"
).strip()

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL", "openrouter/free"
).strip()

HTTP = requests.Session()

HTTP.headers.update({
    "User-Agent": "QuantitativeRiskEngine/7.1",
    "Accept": "application/json",
})


# ============================================================
# GENEL YARDIMCILAR
# ============================================================

def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso() -> str:
    return utc_now().isoformat()


def log(message: Any) -> None:
    print(
        f"[{utc_iso()}] {redact_secrets(message)}",
        flush=True
    )


def redact_secrets(message: Any) -> str:
    text = str(message)

    secrets = [
        GEMINI_API_KEY,
        OPENROUTER_API_KEY,
        TELEGRAM_BOT_TOKEN,
    ]

    for secret in secrets:
        if secret:
            text = text.replace(secret, "[GİZLİ]")

    text = re.sub(
        r"(key=)[^&\s]+",
        r"\1[GİZLİ]",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"/bot[^/]+/",
        "/bot[GİZLİ]/",
        text
    )

    text = re.sub(
        r"Bearer\s+\S+",
        "Bearer [GİZLİ]",
        text,
        flags=re.IGNORECASE
    )

    return text[:1500]


def safe_text(
    value: Any,
    default: str = "Bilinmiyor"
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

    return result if result else default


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


def safe_float(value: Any) -> Optional[float]:
    try:
        if value is None:
            return None

        result = float(value)

        if not math.isfinite(result):
            return None

        return result

    except (TypeError, ValueError, OverflowError):
        return None


def safe_int(value: Any) -> Optional[int]:
    number = safe_float(value)

    if number is None:
        return None

    if not number.is_integer():
        return None

    result = int(number)

    if result < 0:
        return None

    return result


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
                tz=timezone.utc
            )

        text = str(value).strip()

        if not text:
            return None

        if text.endswith("Z"):
            text = text[:-1] + "+00:00"

        parsed = datetime.fromisoformat(text)

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.astimezone(timezone.utc)

    except (TypeError, ValueError, OverflowError, OSError):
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
            indent=2
        )

    temporary.replace(path)


def append_jsonl(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("a", encoding="utf-8") as file:
        file.write(
            json.dumps(data, ensure_ascii=False) + "\n"
        )


def load_prompt() -> str:
    if not PROMPT_FILE.exists():
        return (
            "Python raporunu yorumla. "
            "Eksik verileri uydurma. "
            "Python hesaplamalarını değiştirme."
        )

    try:
        return PROMPT_FILE.read_text(encoding="utf-8")

    except OSError as exc:
        log(f"Prompt okunamadı: {exc}")
        return ""


# ============================================================
# MAÇ VERİSİ NORMALİZASYONU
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


def get_side_object(
    match: dict,
    side: str
) -> Any:
    keys = HOME_KEYS if side == "home" else AWAY_KEYS

    for key in keys:
        if key in match and match[key] is not None:
            return match[key]

    return None


def extract_team_name(
    match: dict,
    side: str
) -> str:
    side_object = get_side_object(match, side)

    if side_object is not None:
        name = safe_text(side_object, "")

        if name:
            return name

    for key in (
        f"{side}_name",
        f"{side}Name",
    ):
        if match.get(key):
            return safe_text(match[key])

    return "Bilinmiyor"


def extract_team_slug(
    match: dict,
    side: str
) -> Optional[str]:
    for key in (
        f"{side}_slug",
        f"{side}Slug",
    ):
        value = match.get(key)

        if isinstance(value, str) and value.strip():
            return value.strip()

    side_object = get_side_object(match, side)

    if isinstance(side_object, dict):
        for key in ("slug", "team_slug", "teamSlug"):
            value = side_object.get(key)

            if isinstance(value, str) and value.strip():
                return value.strip()

    return None


def extract_team_id(
    match: dict,
    side: str
) -> Optional[str]:
    side_object = get_side_object(match, side)

    if isinstance(side_object, dict):
        for key in ("id", "team_id", "teamId"):
            value = side_object.get(key)

            if value is not None:
                return str(value)

    return None


def extract_score(
    match: dict,
    side: str
) -> Optional[int]:
    keys = (
        f"{side}_score",
        f"score_{side}",
        f"{side}Score",
    )

    for key in keys:
        if key in match:
            value = safe_int(match.get(key))

            if value is not None:
                return value

    side_object = get_side_object(match, side)

    if isinstance(side_object, dict):
        for key in ("score", "goals", "points"):
            value = safe_int(side_object.get(key))

            if value is not None:
                return value

    scores = match.get("scores")

    if isinstance(scores, dict):
        for key in (side, f"{side}_score"):
            value = safe_int(scores.get(key))

            if value is not None:
                return value

    return None


def extract_status(match: dict) -> str:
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


def is_finished_match(match: dict) -> bool:
    status = extract_status(match)

    finished_values = {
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

    return status in finished_values


def is_live_match(match: dict) -> bool:
    status = extract_status(match)

    live_values = {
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

    return status in live_values


def extract_kickoff(match: dict) -> Optional[datetime]:
    for key in (
        "time",
        "date",
        "start_time",
        "startTime",
        "kickoff",
        "kickoff_time",
        "scheduled_at",
    ):
        parsed = parse_datetime(match.get(key))

        if parsed is not None:
            return parsed

    return None


def extract_competition(match: dict) -> str:
    for key in (
        "competition",
        "league",
        "tournament",
        "competition_name",
    ):
        if match.get(key):
            return safe_text(match[key])

    return "Bilinmiyor"


def extract_real_match_id(match: dict) -> Optional[str]:
    for key in (
        "id",
        "match_id",
        "matchId",
        "fixture_id",
    ):
        value = match.get(key)

        if value is not None and str(value).strip():
            return str(value).strip()

    return None


def extract_match_nodes(payload: Any) -> list[dict]:
    """
    API yanıtının içindeki maç nesnelerini bulur.

    Yalnızca ev ve deplasman tarafı tanımlanabilen
    nesneler aday maç olarak kabul edilir.
    """

    results: list[dict] = []
    visited: set[int] = set()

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

        home = get_side_object(node, "home")
        away = get_side_object(node, "away")

        if (
            home is not None
            and away is not None
            and extract_team_name(node, "home") != "Bilinmiyor"
            and extract_team_name(node, "away") != "Bilinmiyor"
        ):
            results.append(node)

        for value in node.values():
            if isinstance(value, (dict, list)):
                walk(value)

    walk(payload)

    return results


def make_fixture_key(match: dict) -> str:
    real_id = extract_real_match_id(match)

    if real_id:
        return "id:" + real_id

    components = [
        extract_competition(match),
        normalize_name(extract_team_name(match, "home")),
        normalize_name(extract_team_name(match, "away")),
        str(extract_kickoff(match) or ""),
    ]

    raw = "|".join(components)

    return "hash:" + hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()[:32]


def prepare_fixture(match: dict, sport: str) -> dict:
    return {
        "id": make_fixture_key(match),
        "real_id": extract_real_match_id(match),
        "sport": sport,
        "home_name": extract_team_name(match, "home"),
        "away_name": extract_team_name(match, "away"),
        "home_slug": extract_team_slug(match, "home"),
        "away_slug": extract_team_slug(match, "away"),
        "home_team_id": extract_team_id(match, "home"),
        "away_team_id": extract_team_id(match, "away"),
        "competition": extract_competition(match),
        "kickoff": extract_kickoff(match),
        "status": extract_status(match),
        "url": match.get("url"),
    }


# ============================================================
# TAKIM FİKSTÜRÜ VE GEÇMİŞ VERİSİ
# ============================================================

def fetch_team_schedule(
    client: SportScoreClient,
    sport: str,
    slug: Optional[str],
    cache: dict,
) -> Any:
    if not slug:
        return None

    cache_key = (sport, slug)

    if cache_key in cache:
        return cache[cache_key]

    try:
        response = client.get_team_matches(
            sport=sport,
            slug=slug,
            limit=30
        )

        cache[cache_key] = response

        return response

    except (SportScoreError, ValueError) as exc:
        log(f"Takım fikstürü alınamadı ({slug}): {exc}")
        cache[cache_key] = None

        return None

    except Exception as exc:
        log(
            f"Takım fikstüründe beklenmeyen hata "
            f"({slug}): {type(exc).__name__}"
        )

        cache[cache_key] = None

        return None


def parse_match_history(
    response: Any,
    target_team_name: str,
    target_slug: Optional[str],
    target_team_id: Optional[str],
) -> list[dict]:
    records: list[dict] = []

    target_name = normalize_name(target_team_name)
    target_slug_normalized = normalize_name(target_slug or "")
    target_id = str(target_team_id or "")

    for match in extract_match_nodes(response):
        if not is_finished_match(match):
            continue

        home_score = extract_score(match, "home")
        away_score = extract_score(match, "away")

        if home_score is None or away_score is None:
            continue

        if home_score < 0 or away_score < 0:
            continue

        home_name = extract_team_name(match, "home")
        away_name = extract_team_name(match, "away")

        home_slug = normalize_name(
            extract_team_slug(match, "home") or ""
        )

        away_slug = normalize_name(
            extract_team_slug(match, "away") or ""
        )

        home_id = str(
            extract_team_id(match, "home") or ""
        )

        away_id = str(
            extract_team_id(match, "away") or ""
        )

        home_match = (
            bool(target_name)
            and normalize_name(home_name) == target_name
        ) or (
            bool(target_slug_normalized)
            and home_slug == target_slug_normalized
        ) or (
            bool(target_id)
            and home_id == target_id
        )

        away_match = (
            bool(target_name)
            and normalize_name(away_name) == target_name
        ) or (
            bool(target_slug_normalized)
            and away_slug == target_slug_normalized
        ) or (
            bool(target_id)
            and away_id == target_id
        )

        if home_match == away_match:
            continue

        kickoff = extract_kickoff(match)

        if home_match:
            scored = home_score
            conceded = away_score
        else:
            scored = away_score
            conceded = home_score

        records.append({
            "scored": scored,
            "conceded": conceded,
            "date": kickoff,
            "match_id": extract_real_match_id(match),
        })

    unique: dict[tuple, dict] = {}

    for item in records:
        key = (
            item["match_id"]
            or (
                item["scored"],
                item["conceded"],
                item["date"].isoformat()
                if item["date"] else None
            )
        )

        unique[key] = item

    result = list(unique.values())

    result.sort(
        key=lambda item: (
            item["date"] is not None,
            item["date"] or datetime.min.replace(
                tzinfo=timezone.utc
            )
        ),
        reverse=True
    )

    return result[:20]


def fetch_team_history(
    client: SportScoreClient,
    sport: str,
    team_name: str,
    team_slug: Optional[str],
    team_id: Optional[str],
    cache: dict,
) -> list[dict]:
    response = fetch_team_schedule(
        client,
        sport,
        team_slug,
        cache
    )

    if response is None:
        return []

    return parse_match_history(
        response,
        team_name,
        team_slug,
        team_id
    )


def discover_upcoming_fixtures(
    client: SportScoreClient,
    sport: str,
    cache: dict,
) -> tuple[list[dict], int, int]:
    """
    SportScore matches endpoint canlı/yakın geçmiş
    maçları sunar.

    Buradan takımlar keşfedilir. Daha sonra her takımın
    schedule endpoint'inden yaklaşan maçlar aranır.

    Bu yöntem küresel fikstür listesinin eksiksiz
    olduğunu garanti etmez.
    """

    log(f"{sport.upper()}: başlangıç maç listesi alınıyor.")

    seed_matches = client.get_matches(
        sport=sport,
        limit=50
    )

    seed_teams: dict[str, dict] = {}

    for match in seed_matches:
        if not isinstance(match, dict):
            continue

        for side in ("home", "away"):
            slug = extract_team_slug(match, side)

            if not slug:
                continue

            seed_teams.setdefault(
                slug,
                {
                    "name": extract_team_name(match, side),
                    "slug": slug,
                    "team_id": extract_team_id(match, side),
                }
            )

    team_items = list(seed_teams.values())[:MAX_SEED_TEAMS]

    log(
        f"{sport.upper()}: "
        f"{len(team_items)} takım fikstürü taranacak."
    )

    now = utc_now()

    fixtures: dict[str, dict] = {}

    for team in team_items:
        response = fetch_team_schedule(
            client,
            sport,
            team["slug"],
            cache
        )

        if response is None:
            continue

        for match in extract_match_nodes(response):
            kickoff = extract_kickoff(match)

            if kickoff is None or kickoff <= now:
                continue

            if is_finished_match(match) or is_live_match(match):
                continue

            fixture = prepare_fixture(match, sport)

            if (
                fixture["home_name"] == "Bilinmiyor"
                or fixture["away_name"] == "Bilinmiyor"
            ):
                continue

            key = fixture["id"]

            fixtures[key] = {
                "raw": match,
                "fixture": fixture,
            }

    results = list(fixtures.values())

    results.sort(
        key=lambda item: item["fixture"]["kickoff"]
        or datetime.max.replace(tzinfo=timezone.utc)
    )

    log(
        f"{sport.upper()}: "
        f"{len(results)} yaklaşan maç bulundu."
    )

    return results, len(seed_matches), len(team_items)


# ============================================================
# TAKIM İSTATİSTİKLERİ
# ============================================================

def weighted_mean(
    values: list[float]
) -> Optional[float]:
    if not values:
        return None

    array = np.asarray(values, dtype=float)

    weights = np.power(
        0.90,
        np.arange(array.size)
    )

    return float(
        np.average(array, weights=weights)
    )


def summarize_history(history: list[dict]) -> dict:
    scored = [
        float(item["scored"])
        for item in history
        if item.get("scored") is not None
    ]

    conceded = [
        float(item["conceded"])
        for item in history
        if item.get("conceded") is not None
    ]

    dates = [
        item["date"]
        for item in history
        if item.get("date") is not None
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
# VERİ KALİTESİ
# ============================================================

def calculate_data_quality(
    fixture: dict,
    home_stats: dict,
    away_stats: dict,
) -> tuple[int, list[str], dict]:
    """
    100 puanlık veri kalite sistemi.

    Bağımsız kaynak doğrulaması yapılmadığında
    bu kriterden sıfır puan verilir.

    Bu nedenle tek sağlayıcıyla teorik maksimum
    puan 90'dır.
    """

    score = 0
    notes: list[str] = []
    breakdown: dict[str, int] = {}

    # --------------------------------------------------------
    # 1. Fikstür bütünlüğü: 25 puan
    # --------------------------------------------------------

    fixture_score = 0

    if fixture.get("real_id"):
        fixture_score += 8
    else:
        notes.append(
            "Gerçek API maç kimliği bulunamadı."
        )

    if fixture.get("kickoff"):
        fixture_score += 7
    else:
        notes.append(
            "Maç başlangıç zamanı bulunamadı."
        )

    if fixture.get("status"):
        fixture_score += 5
    else:
        notes.append(
            "Maç durum alanı bulunamadı."
        )

    if (
        fixture.get("home_name") != "Bilinmiyor"
        and fixture.get("away_name") != "Bilinmiyor"
    ):
        fixture_score += 5
    else:
        notes.append(
            "Takım isimleri eksik."
        )

    breakdown["fixture_integrity"] = fixture_score
    score += fixture_score

    # --------------------------------------------------------
    # 2. Geçmiş maç örnek büyüklüğü: 30 puan
    # --------------------------------------------------------

    history_score = 0

    for label, stats in (
        ("Ev sahibi", home_stats),
        ("Deplasman", away_stats),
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

    # --------------------------------------------------------
    # 3. Veri güncelliği: 15 puan
    # --------------------------------------------------------

    freshness_score = 0
    now = utc_now()

    for label, stats in (
        ("Ev sahibi", home_stats),
        ("Deplasman", away_stats),
    ):
        latest = stats.get("latest_date")

        if latest is None:
            notes.append(
                f"{label} geçmiş maçlarının tarihi bilinmiyor."
            )
            continue

        age_days = (now - latest).days

        if 0 <= age_days <= 60:
            freshness_score += 7.5

        elif 61 <= age_days <= 120:
            freshness_score += 4

        else:
            notes.append(
                f"{label} geçmiş maç verisi eski: {age_days} gün."
            )

    breakdown["freshness"] = int(freshness_score)
    score += int(freshness_score)

    # --------------------------------------------------------
    # 4. İstatistiksel bütünlük: 20 puan
    # --------------------------------------------------------

    statistics_score = 0

    for label, stats in (
        ("Ev sahibi", home_stats),
        ("Deplasman", away_stats),
    ):
        if (
            stats["scored_mean"] is not None
            and stats["conceded_mean"] is not None
        ):
            statistics_score += 5

        else:
            notes.append(
                f"{label} gol/sayı ortalamaları eksik."
            )

        if (
            stats["scored_std"] is not None
            and stats["conceded_std"] is not None
        ):
            statistics_score += 5

        else:
            notes.append(
                f"{label} standart sapma verisi eksik."
            )

    breakdown["statistical_integrity"] = statistics_score
    score += statistics_score

    # --------------------------------------------------------
    # 5. Bağımsız kaynak doğrulaması: 10 puan
    # --------------------------------------------------------

    breakdown["independent_verification"] = 0

    notes.append(
        "Bağımsız ikinci veri sağlayıcısı kullanılmadı; "
        "bağımsız doğrulama puanı sıfır."
    )

    return min(score, 100), notes, breakdown


# ============================================================
# FUTBOL MODELİ
# ============================================================

def football_expected_goals(
    home_stats: dict,
    away_stats: dict,
) -> tuple[float, float]:
    required = [
        home_stats["scored_mean"],
        home_stats["conceded_mean"],
        away_stats["scored_mean"],
        away_stats["conceded_mean"],
    ]

    if any(value is None for value in required):
        raise ValueError(
            "Beklenen gol hesabı için takım verileri eksik."
        )

    home_lambda = math.sqrt(
        max(0.05, home_stats["scored_mean"])
        * max(0.05, away_stats["conceded_mean"])
    ) * 1.08

    away_lambda = math.sqrt(
        max(0.05, away_stats["scored_mean"])
        * max(0.05, home_stats["conceded_mean"])
    ) / 1.08

    return (
        float(np.clip(home_lambda, 0.10, 5.0)),
        float(np.clip(away_lambda, 0.10, 5.0)),
    )


def football_monte_carlo(
    home_lambda: float,
    away_lambda: float,
) -> dict:
    home_goals = rng.poisson(
        home_lambda,
        MONTE_CARLO_RUNS
    )

    away_goals = rng.poisson(
        away_lambda,
        MONTE_CARLO_RUNS
    )

    total = home_goals + away_goals

    return {
        "home_win": float(np.mean(home_goals > away_goals)),
        "draw": float(np.mean(home_goals == away_goals)),
        "away_win": float(np.mean(home_goals < away_goals)),
        "btts": float(
            np.mean(
                (home_goals > 0)
                & (away_goals > 0)
            )
        ),
        "over_15": float(np.mean(total >= 2)),
        "over_25": float(np.mean(total >= 3)),
        "over_35": float(np.mean(total >= 4)),
        "expected_total": float(np.mean(total)),
        "home_goals_mean": float(np.mean(home_goals)),
        "away_goals_mean": float(np.mean(away_goals)),
    }


def football_stress_test(
    home_lambda: float,
    away_lambda: float,
) -> dict:
    home_factor = rng.uniform(
        0.85,
        1.15,
        STRESS_RUNS
    )

    away_factor = rng.uniform(
        0.85,
        1.15,
        STRESS_RUNS
    )

    home_goals = rng.poisson(
        np.maximum(
            0.05,
            home_lambda * home_factor
        )
    )

    away_goals = rng.poisson(
        np.maximum(
            0.05,
            away_lambda * away_factor
        )
    )

    return {
        "home_win": float(np.mean(home_goals > away_goals)),
        "draw": float(np.mean(home_goals == away_goals)),
        "away_win": float(np.mean(home_goals < away_goals)),
    }


def football_bootstrap(
    home_stats: dict,
    away_stats: dict,
) -> dict:
    arrays = [
        home_stats["scored"],
        home_stats["conceded"],
        away_stats["scored"],
        away_stats["conceded"],
    ]

    if any(len(values) < 3 for values in arrays):
        raise ValueError(
            "Bootstrap için her takımda en az 3 gözlem gerekli."
        )

    hs, hc, aws, awc = arrays

    sampled_hs = rng.choice(
        hs,
        size=(BOOTSTRAP_RUNS, len(hs)),
        replace=True
    ).mean(axis=1)

    sampled_hc = rng.choice(
        hc,
        size=(BOOTSTRAP_RUNS, len(hc)),
        replace=True
    ).mean(axis=1)

    sampled_aws = rng.choice(
        aws,
        size=(BOOTSTRAP_RUNS, len(aws)),
        replace=True
    ).mean(axis=1)

    sampled_awc = rng.choice(
        awc,
        size=(BOOTSTRAP_RUNS, len(awc)),
        replace=True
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

    return {
        "home_win": float(np.mean(home_goals > away_goals)),
        "draw": float(np.mean(home_goals == away_goals)),
        "away_win": float(np.mean(home_goals < away_goals)),
    }


# ============================================================
# BASKETBOL MODELİ
# ============================================================

def basketball_expected_points(
    home_stats: dict,
    away_stats: dict,
) -> tuple[float, float]:
    required = [
        home_stats["scored_mean"],
        home_stats["conceded_mean"],
        away_stats["scored_mean"],
        away_stats["conceded_mean"],
    ]

    if any(value is None for value in required):
        raise ValueError(
            "Beklenen basketbol skoru için veriler eksik."
        )

    home_expected = math.sqrt(
        max(1.0, home_stats["scored_mean"])
        * max(1.0, away_stats["conceded_mean"])
    ) * 1.025

    away_expected = math.sqrt(
        max(1.0, away_stats["scored_mean"])
        * max(1.0, home_stats["conceded_mean"])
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
    home_sd = max(5.0, home_sd)
    away_sd = max(5.0, away_sd)

    home_scores = np.maximum(
        0,
        np.rint(
            rng.normal(
                home_expected,
                home_sd,
                MONTE_CARLO_RUNS
            )
        )
    )

    away_scores = np.maximum(
        0,
        np.rint(
            rng.normal(
                away_expected,
                away_sd,
                MONTE_CARLO_RUNS
            )
        )
    )

    return {
        "home_win_regulation": float(
            np.mean(home_scores > away_scores)
        ),
        "away_win_regulation": float(
            np.mean(away_scores > home_scores)
        ),
        "tie_regulation": float(
            np.mean(home_scores == away_scores)
        ),
        "home_score_mean": float(np.mean(home_scores)),
        "away_score_mean": float(np.mean(away_scores)),
        "total_mean": float(
            np.mean(home_scores + away_scores)
        ),
    }


def basketball_stress_test(
    home_expected: float,
    away_expected: float,
    home_sd: float,
    away_sd: float,
) -> dict:
    home_factor = rng.uniform(
        0.90,
        1.10,
        STRESS_RUNS
    )

    away_factor = rng.uniform(
        0.90,
        1.10,
        STRESS_RUNS
    )

    home_scores = rng.normal(
        home_expected * home_factor,
        max(5.0, home_sd),
        STRESS_RUNS
    )

    away_scores = rng.normal(
        away_expected * away_factor,
        max(5.0, away_sd),
        STRESS_RUNS
    )

    return {
        "home_win": float(np.mean(home_scores > away_scores)),
        "away_win": float(np.mean(away_scores > home_scores)),
    }


def basketball_bootstrap(
    home_stats: dict,
    away_stats: dict,
) -> dict:
    arrays = [
        home_stats["scored"],
        home_stats["conceded"],
        away_stats["scored"],
        away_stats["conceded"],
    ]

    if any(len(values) < 3 for values in arrays):
        raise ValueError(
            "Basketbol bootstrap için en az 3 gözlem gerekli."
        )

    hs, hc, aws, awc = arrays

    sampled_hs = rng.choice(
        hs,
        size=(BOOTSTRAP_RUNS, len(hs)),
        replace=True
    ).mean(axis=1)

    sampled_hc = rng.choice(
        hc,
        size=(BOOTSTRAP_RUNS, len(hc)),
        replace=True
    ).mean(axis=1)

    sampled_aws = rng.choice(
        aws,
        size=(BOOTSTRAP_RUNS, len(aws)),
        replace=True
    ).mean(axis=1)

    sampled_awc = rng.choice(
        awc,
        size=(BOOTSTRAP_RUNS, len(awc)),
        replace=True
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
        max(5.0, float(np.std(hs))),
        BOOTSTRAP_RUNS
    )

    away_noise = rng.normal(
        0,
        max(5.0, float(np.std(aws))),
        BOOTSTRAP_RUNS
    )

    simulated_home = home_points + home_noise
    simulated_away = away_points + away_noise

    # Sürekli normal dağılımda eşitlik olasılığı
    # ayrı bir bahis pazarı olarak raporlanmaz.
    return {
        "home_win": float(
            np.mean(simulated_home > simulated_away)
        ),
        "away_win": float(
            np.mean(simulated_away > simulated_home)
        ),
    }


# ============================================================
# MAÇ ANALİZİ
# ============================================================

def analyze_match(
    client: SportScoreClient,
    raw_match: dict,
    sport: str,
    schedule_cache: dict,
) -> dict:
    fixture = prepare_fixture(raw_match, sport)

    if (
        fixture["home_name"] == "Bilinmiyor"
        or fixture["away_name"] == "Bilinmiyor"
    ):
        raise ValueError("Takım isimleri belirlenemedi.")

    home_history = fetch_team_history(
        client,
        sport,
        fixture["home_name"],
        fixture["home_slug"],
        fixture["home_team_id"],
        schedule_cache,
    )

    away_history = fetch_team_history(
        client,
        sport,
        fixture["away_name"],
        fixture["away_slug"],
        fixture["away_team_id"],
        schedule_cache,
    )

    home_stats = summarize_history(home_history)
    away_stats = summarize_history(away_history)

    quality, quality_notes, breakdown = calculate_data_quality(
        fixture,
        home_stats,
        away_stats
    )

    result = {
        "fixture": fixture,
        "quality": quality,
        "quality_notes": quality_notes,
        "quality_breakdown": breakdown,
        "history": {
            "home_matches": home_stats["matches"],
            "away_matches": away_stats["matches"],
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
            home_stats,
            away_stats
        )

        mc = football_monte_carlo(
            home_lambda,
            away_lambda
        )

        stress = football_stress_test(
            home_lambda,
            away_lambda
        )

        bootstrap = football_bootstrap(
            home_stats,
            away_stats
        )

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
            "Ev/deplasman özelinde ayrı geçmiş performans modeli yok.",
            "Tek veri sağlayıcısı kullanıldı.",
        ])

    elif sport == "basketball":
        home_expected, away_expected = basketball_expected_points(
            home_stats,
            away_stats
        )

        home_sd = (
            home_stats["scored_std"]
            or max(8.0, home_expected * 0.10)
        )

        away_sd = (
            away_stats["scored_std"]
            or max(8.0, away_expected * 0.10)
        )

        mc = basketball_monte_carlo(
            home_expected,
            away_expected,
            home_sd,
            away_sd
        )

        stress = basketball_stress_test(
            home_expected,
            away_expected,
            home_sd,
            away_sd
        )

        bootstrap = basketball_bootstrap(
            home_stats,
            away_stats
        )

        result["model"] = {
            "type": "Temel skor dağılımı modeli",
            "home_expected_points": home_expected,
            "away_expected_points": away_expected,
            "home_score_sd": home_sd,
            "away_score_sd": away_sd,
        }

        result["limitations"].extend([
            "Pace kullanılmadı.",
            "Hücum ve savunma verimliliği kullanılmadı.",
            "Oyuncu rotasyonu ve sakatlıklar kullanılmadı.",
            "Dinlenme ve back-to-back verileri kullanılmadı.",
            "Uzatma süresi modellenmedi.",
            "Tek veri sağlayıcısı kullanıldı.",
        ])

    else:
        raise ValueError(
            f"Desteklenmeyen spor: {sport}"
        )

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
# AI - GEMINI
# ============================================================

def call_gemini(
    statistical_report: str,
    prompt: str,
) -> Optional[str]:
    if not GEMINI_API_KEY:
        log("Gemini API anahtarı bulunamadı.")
        return None

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{GEMINI_MODEL}:generateContent"
    )

    instruction = f"""
{prompt}

EK GÖREV VE SINIRLAR:

1. Python sayısal sonuçlarını değiştirme.
2. Olmayan veri, sakatlık, kadro veya oran uydurma.
3. Yapılmayan analizleri yapılmış gibi gösterme.
4. Simülasyonların gerçek tekrar sayılarını rapordan al.
5. Veri kalitesi 80 altında olan maçı önerme.
6. Kullanıcı oran sağlamadıysa EV hesaplama.
7. Tahmin olasılığı ile bahis önerisini ayır.
8. Model sınırlamalarını açıkça belirt.
9. Tek veri sağlayıcısı kullanıldığını unutma.
10. SportScore fikstür keşfinin kapsamının sınırlı
    olabileceğini belirt.

PYTHON RAPORU:

{statistical_report}
"""

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": instruction}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 5000,
        }
    }

    try:
        response = HTTP.post(
            url,
            params={"key": GEMINI_API_KEY},
            json=payload,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        data = response.json()

        candidates = data.get("candidates", [])

        if not candidates:
            log("Gemini yanıt üretmedi.")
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
        log(f"Gemini bağlantı hatası: {exc}")
        return None

    except (ValueError, KeyError, TypeError) as exc:
        log(f"Gemini yanıtı okunamadı: {exc}")
        return None


# ============================================================
# AI - OPENROUTER
# ============================================================

def call_openrouter(
    statistical_report: str,
    gemini_report: Optional[str],
    prompt: str,
) -> Optional[str]:
    if not OPENROUTER_API_KEY:
        log("OpenRouter API anahtarı bulunamadı.")
        return None

    url = "https://openrouter.ai/api/v1/chat/completions"

    critic_prompt = f"""
Sen QUANTITATIVE RISK ENGINE sisteminin
ikinci görüş ve eleştiri katmanısın.

Görevin Python hesaplamalarını yeniden yapmak değil,
raporun tutarlılığını ve Gemini yorumunun güvenilirliğini
eleştirel biçimde değerlendirmektir.

KURALLAR:

- Veri uydurma.
- Olmayan oran ekleme.
- Python sonuçlarını değiştirme.
- Gemini görüşünü bağımsız doğrulama sayma.
- Eksik verileri açıkça belirt.
- Veri kalite eşiğinin altındaki maçı destekleme.
- EV hesaplanmamışsa kârlılık iddiası üretme.
- Gerçekten yapılmamış simülasyonu yapılmış gibi gösterme.

SİSTEM PROMPT'U:

{prompt}

PYTHON RAPORU:

{statistical_report}

GEMINI RAPORU:

{gemini_report or "Gemini yanıtı alınamadı."}

ÇIKTI:

1. Kritik hata ve tutarsızlıklar.
2. Model sınırlamaları.
3. Veri kalitesi sorunları.
4. Gemini yorumundaki aşırı iddialar.
5. Python raporuyla uyuşmayan noktalar.
6. Genel güvenilirlik değerlendirmesi.
"""

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {
                "role": "user",
                "content": critic_prompt
            }
        ],
        "temperature": 0.2,
        "max_tokens": 4000,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        response = HTTP.post(
            url,
            headers=headers,
            json=payload,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        data = response.json()

        choices = data.get("choices", [])

        if not choices:
            log("OpenRouter yanıt üretmedi.")
            return None

        content = choices[0].get(
            "message", {}
        ).get("content")

        if isinstance(content, list):
            content = "\n".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict)
            )

        if not isinstance(content, str):
            return None

        return content.strip() or None

    except requests.RequestException as exc:
        log(f"OpenRouter bağlantı hatası: {exc}")
        return None

    except (ValueError, KeyError, TypeError) as exc:
        log(f"OpenRouter yanıtı okunamadı: {exc}")
        return None


# ============================================================
# RAPORLAMA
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
        f"- API maç durumu: {fixture['status'] or 'Bilinmiyor'}",
        f"- Gerçek maç kimliği: {fixture['real_id'] or 'Bulunamadı'}",
        f"- Veri kalitesi: {result['quality']}/100",
        f"- Karar: {result['decision']}",
    ]

    if result["history"]:
        lines.extend([
            f"- Ev sahibi geçmiş maç: "
            f"{result['history']['home_matches']}",
            f"- Deplasman geçmiş maç: "
            f"{result['history']['away_matches']}",
        ])

    if result.get("quality_breakdown"):
        lines.extend([
            "",
            "### Veri kalite puanı dağılımı",
        ])

        for key, value in result["quality_breakdown"].items():
            lines.append(f"- {key}: {value} puan")

    if result["model"] is not None:
        model = result["model"]

        lines.extend([
            "",
            f"### Model: {model['type']}",
        ])

        if "home_expected_goals" in model:
            lines.extend([
                f"- Ev sahibi beklenen gol: "
                f"{model['home_expected_goals']:.2f}",
                f"- Deplasman beklenen gol: "
                f"{model['away_expected_goals']:.2f}",
            ])

        if "home_expected_points" in model:
            lines.extend([
                f"- Ev sahibi beklenen sayı: "
                f"{model['home_expected_points']:.2f}",
                f"- Deplasman beklenen sayı: "
                f"{model['away_expected_points']:.2f}",
            ])

    mc = result.get("monte_carlo")

    if mc is not None:
        lines.extend([
            "",
            f"### Monte Carlo ({mc['runs']:,} tekrar)",
        ])

        for key, value in mc.items():
            if key == "runs":
                continue

            if key.endswith("_mean"):
                lines.append(
                    f"- {key}: {value:.2f}"
                )
            else:
                lines.append(
                    f"- {key}: {percentage(value)}"
                )

    stress = result.get("stress_test")

    if stress is not None:
        lines.extend([
            "",
            f"### Stres testi ({stress['runs']:,} senaryo)",
        ])

        for key, value in stress.items():
            if key != "runs":
                lines.append(
                    f"- {key}: {percentage(value)}"
                )

    bootstrap = result.get("bootstrap")

    if bootstrap is not None:
        lines.extend([
            "",
            f"### Bootstrap ({bootstrap['runs']:,} tekrar)",
        ])

        for key, value in bootstrap.items():
            if key != "runs":
                lines.append(
                    f"- {key}: {percentage(value)}"
                )

    if result.get("quality_notes"):
        lines.extend([
            "",
            "### Veri kalitesi uyarıları",
        ])

        lines.extend(
            f"- {note}"
            for note in result["quality_notes"]
        )

    if result.get("limitations"):
        lines.extend([
            "",
            "### Model sınırlamaları",
        ])

        lines.extend(
            f"- {item}"
            for item in result["limitations"]
        )

    lines.extend([
        "",
        "**Bahis kararı:** Misli oranı sağlanmadığından "
        "EV ve değer bahsi hesaplanmadı.",
        "",
        "---",
        "",
    ])

    return "\n".join(lines)


def build_report(
    football_results: list[dict],
    basketball_results: list[dict],
    discovery_info: dict,
) -> str:
    lines = [
        "# QUANTITATIVE RISK ENGINE V7.1",
        "",
        f"Rapor zamanı: {utc_iso()}",
        "",
        "## Sistem bilgileri",
        "",
        f"- Monte Carlo hedefi: {MONTE_CARLO_RUNS:,}",
        f"- Stres testi hedefi: {STRESS_RUNS:,}",
        f"- Bootstrap hedefi: {BOOTSTRAP_RUNS:,}",
        f"- Minimum veri kalitesi: {MIN_DATA_QUALITY}/100",
        "- Veri sağlayıcısı: SportScore",
        "- Bağımsız kaynak doğrulaması: Yapılmadı",
        "- Kullanıcı oranı: Sağlanmadı",
        "",
        "## Fikstür keşfi sınırlamaları",
        "",
        "SportScore matches endpoint'i canlı ve yakın geçmiş "
        "maçlarını sunar. Yaklaşan maçlar, keşfedilen "
        "takımların takım fikstürlerinden aranmıştır.",
        "",
        "Bu yöntem bütün liglerin ve yaklaşan maçların "
        "eksiksiz listesini garanti etmez.",
        "",
    ]

    for sport, info in discovery_info.items():
        lines.extend([
            f"### {sport.upper()}",
            f"- Başlangıç maç sayısı: {info['seed_matches']}",
            f"- Taranan takım sayısı: {info['teams_scanned']}",
            f"- Bulunan yaklaşan maç: {info['upcoming_found']}",
            f"- API hatası: {info['error'] or 'Yok'}",
            "",
        ])

    lines.extend([
        "## Futbol analizleri",
        "",
    ])

    if football_results:
        for result in football_results:
            lines.append(format_match(result))
    else:
        lines.extend([
            "Analiz edilebilir futbol maçı bulunamadı.",
            "",
        ])

    lines.extend([
        "## Basketbol analizleri",
        "",
    ])

    if basketball_results:
        for result in basketball_results:
            lines.append(format_match(result))
    else:
        lines.extend([
            "Analiz edilebilir basketbol maçı bulunamadı.",
            "",
        ])

    lines.extend([
        "## Genel sistem uyarıları",
        "",
        "- Veri kalitesi 80 altında ise simülasyon yapılmaz.",
        "- Tek veri sağlayıcısı bağımsız doğrulama değildir.",
        "- Monte Carlo model doğruluğu garantisi değildir.",
        "- Bootstrap tüm model belirsizliklerini kapsamaz.",
        "- Kullanıcı oranı olmadan EV hesaplanmaz.",
        "- Yapay zekâ yorumları Python hesaplamalarının yerine geçmez.",
        "- Tahmin olasılıkları kesin sonuç değildir.",
        "",
        "Veri kaynağı: [SportScore](https://sportscore.com/)",
        "",
    ])

    return "\n".join(lines)


# ============================================================
# TAHMİN KAYDI
# ============================================================

def load_existing_prediction_ids() -> set[str]:
    existing: set[str] = set()

    if not PREDICTIONS_FILE.exists():
        return existing

    try:
        with PREDICTIONS_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:
            for line in file:
                try:
                    item = json.loads(line)

                    key = item.get("fixture_id")

                    if key:
                        existing.add(str(key))

                except json.JSONDecodeError:
                    continue

    except OSError as exc:
        log(f"Tahmin geçmişi okunamadı: {exc}")

    return existing


def save_predictions(results: list[dict]) -> int:
    saved = 0
    now = utc_now()

    existing_ids = load_existing_prediction_ids()

    for result in results:
        fixture = result["fixture"]

        if result["quality"] < MIN_DATA_QUALITY:
            continue

        if result["monte_carlo"] is None:
            continue

        # Gerçek API kimliği yoksa tahmin kaydı oluşturma.
        if not fixture.get("real_id"):
            continue

        kickoff = parse_datetime(fixture.get("kickoff"))

        if kickoff is None or kickoff <= now:
            continue

        fixture_key = fixture["id"]

        if fixture_key in existing_ids:
            continue

        prediction = {
            "engine_version": ENGINE_VERSION,
            "fixture_id": fixture_key,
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
        }

        append_jsonl(
            PREDICTIONS_FILE,
            prediction
        )

        existing_ids.add(fixture_key)
        saved += 1

    return saved


# ============================================================
# KALICI HAFIZA
# ============================================================

def update_memory(
    football_count: int,
    basketball_count: int,
    prediction_count: int,
) -> None:
    memory = safe_json_load(
        MEMORY_FILE,
        {
            "engine_version": ENGINE_VERSION,
            "runs": 0,
            "football_matches_seen": 0,
            "basketball_matches_seen": 0,
            "predictions_saved": 0,
            "last_run": None,
        }
    )

    if not isinstance(memory, dict):
        memory = {}

    memory["engine_version"] = ENGINE_VERSION

    memory["runs"] = (
        int(memory.get("runs", 0)) + 1
    )

    memory["football_matches_seen"] = (
        int(memory.get("football_matches_seen", 0))
        + football_count
    )

    memory["basketball_matches_seen"] = (
        int(memory.get("basketball_matches_seen", 0))
        + basketball_count
    )

    memory["predictions_saved"] = (
        int(memory.get("predictions_saved", 0))
        + prediction_count
    )

    memory["last_run"] = utc_iso()

    atomic_json_save(
        MEMORY_FILE,
        memory
    )


# ============================================================
# TELEGRAM
# ============================================================

def split_telegram_message(text: str) -> list[str]:
    chunks: list[str] = []

    while len(text) > MAX_TELEGRAM_LENGTH:
        split_at = text.rfind(
            "\n",
            0,
            MAX_TELEGRAM_LENGTH
        )

        if split_at <= 0:
            split_at = MAX_TELEGRAM_LENGTH

        chunks.append(text[:split_at])
        text = text[split_at:].lstrip()

    if text:
        chunks.append(text)

    return chunks


def send_telegram(message: str) -> bool:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        log("Telegram bilgileri eksik.")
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
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            data = response.json()

            if not data.get("ok", False):
                success = False
                log("Telegram API mesajı kabul etmedi.")

        except requests.RequestException as exc:
            success = False
            log(f"Telegram bağlantı hatası: {exc}")

        except (ValueError, TypeError) as exc:
            success = False
            log(f"Telegram yanıt hatası: {exc}")

        time.sleep(0.3)

    return success


# ============================================================
# SPOR ANALİZİ
# ============================================================

def run_sport(
    client: SportScoreClient,
    sport: str,
) -> tuple[list[dict], dict]:
    schedule_cache: dict = {}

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
                schedule_cache
            )
        )

        info["seed_matches"] = seed_count
        info["teams_scanned"] = teams_scanned
        info["upcoming_found"] = len(fixtures)

    except Exception as exc:
        info["error"] = redact_secrets(exc)

        log(
            f"{sport.upper()} fikstür keşfi başarısız: "
            f"{type(exc).__name__}"
        )

        return [], info

    results: list[dict] = []

    for item in fixtures:
        raw_match = item["raw"]

        try:
            result = analyze_match(
                client,
                raw_match,
                sport,
                schedule_cache
            )

            results.append(result)

            log(
                f"{result['fixture']['home_name']} - "
                f"{result['fixture']['away_name']}: "
                f"{result['decision']} "
                f"({result['quality']}/100)"
            )

        except Exception as exc:
            fixture = item["fixture"]

            log(
                f"Maç analizi hatası: "
                f"{fixture['home_name']} - "
                f"{fixture['away_name']}: "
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
# ANA PROGRAM
# ============================================================

def main() -> int:
    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    log(
        f"QUANTITATIVE RISK ENGINE V{ENGINE_VERSION} başladı."
    )

    log(
        f"Monte Carlo={MONTE_CARLO_RUNS:,}, "
        f"Stres={STRESS_RUNS:,}, "
        f"Bootstrap={BOOTSTRAP_RUNS:,}"
    )

    prompt = load_prompt()

    client = SportScoreClient()

    discovery_info: dict = {}

    try:
        football_results, football_info = run_sport(
            client,
            "football"
        )

        basketball_results, basketball_info = run_sport(
            client,
            "basketball"
        )

        discovery_info["football"] = football_info
        discovery_info["basketball"] = basketball_info

    finally:
        client.close()

    all_results = (
        football_results
        + basketball_results
    )

    statistical_report = build_report(
        football_results,
        basketball_results,
        discovery_info
    )

    gemini_report = call_gemini(
        statistical_report,
        prompt
    )

    openrouter_report = call_openrouter(
        statistical_report,
        gemini_report,
        prompt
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

    timestamp = utc_now().strftime(
        "%Y-%m-%d_%H-%M-%S"
    )

    report_path = (
        REPORTS_DIR
        / f"analysis_{timestamp}.md"
    )

    report_path.write_text(
        final_report,
        encoding="utf-8"
    )

    latest_path = REPORTS_DIR / "latest.md"

    latest_path.write_text(
        final_report,
        encoding="utf-8"
    )

    saved_predictions = save_predictions(
        all_results
    )

    update_memory(
        football_count=len(football_results),
        basketball_count=len(basketball_results),
        prediction_count=saved_predictions,
    )

    telegram_sent = send_telegram(
        final_report
    )

    log(f"Rapor kaydedildi: {report_path.name}")
    log(f"Toplam maç: {len(all_results)}")
    log(f"Yeni tahmin kaydı: {saved_predictions}")
    log(f"Telegram gönderildi: {telegram_sent}")

    # Her iki spor dalında da fikstür API'si başarısızsa
    # çalışma başarısız kabul edilir.
    both_sources_failed = (
        bool(football_info["error"])
        and bool(basketball_info["error"])
    )

    if both_sources_failed:
        log("Her iki spor dalının veri kaynağı da başarısız.")
        return 1

    log("Analiz süreci tamamlandı.")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())

    except KeyboardInterrupt:
        log("Program durduruldu.")
        raise SystemExit(130)

    except Exception as exc:
        log(
            f"Kritik sistem hatası: "
            f"{type(exc).__name__}: {exc}"
        )

        raise SystemExit(1)
