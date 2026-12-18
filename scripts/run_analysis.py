# ============================================================
# QUANTITATIVE RISK ENGINE V7.1
# Football + Basketball | Gemini + OpenRouter | Telegram
# ============================================================

from __future__ import annotations

import json
import math
import os
import re
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from typing import Any, Optional

import numpy as np
import requests

from sportscore_client import SportScoreClient


# ============================================================
# 1. CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports"
PROMPT_PATH = ROOT / "scripts" / "prompt.md"
MEMORY_PATH = ROOT / "memory.json"
PREDICTIONS_PATH = ROOT / "predictions.jsonl"

TZ = ZoneInfo("Europe/Istanbul")

QUALITY_THRESHOLD = 80

MONTE_CARLO_N = 500_000
STRESS_TEST_N = 250_000
BOOTSTRAP_N = 50_000

MAX_FIXTURES_PER_SPORT = 50
MAX_DETAIL_REQUESTS_PER_SPORT = 30
MAX_HISTORY_PER_TEAM = 20

UPCOMING_HOURS = 48

RNG_SEED = int(os.getenv("RNG_SEED", "7102026"))
HTTP_TIMEOUT = max(5, int(os.getenv("HTTP_TIMEOUT", "20")))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openrouter/free"
)

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "QuantitativeRiskEngine/7.1"
})


# ============================================================
# 2. GENERAL HELPERS
# ============================================================

def now_local() -> datetime:
    return datetime.now(TZ)


def parse_datetime(value: Any) -> Optional[datetime]:
    if not value:
        return None

    try:
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(
                value,
                timezone.utc
            ).astimezone(TZ)

        if not isinstance(value, str):
            return None

        value = value.strip().replace("Z", "+00:00")
        result = datetime.fromisoformat(value)

        if result.tzinfo is None:
            result = result.replace(tzinfo=timezone.utc)

        return result.astimezone(TZ)

    except (ValueError, TypeError, OverflowError, OSError):
        return None


def to_float(value: Any) -> Optional[float]:
    if value is None or isinstance(value, bool):
        return None

    try:
        number = float(value)

        if math.isfinite(number):
            return number

    except (TypeError, ValueError):
        pass

    return None


def normalize_name(value: Any) -> str:
    if not isinstance(value, str):
        return ""

    return re.sub(
        r"[^a-z0-9]",
        "",
        value.casefold()
    )


def get_name(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()

    if isinstance(value, dict):
        for key in ("name", "title", "short_name"):
            result = value.get(key)

            if isinstance(result, str) and result.strip():
                return result.strip()

    return ""


def get_team_name(fixture: dict, side: str) -> str:
    return get_name(
        fixture.get(side)
        or fixture.get(f"{side}_team")
    )


def get_team_slug(
    fixture: dict,
    side: str
) -> Optional[str]:

    team = (
        fixture.get(side)
        or fixture.get(f"{side}_team")
    )

    candidates = []

    if isinstance(team, dict):
        candidates.append(team.get("slug"))

    candidates.extend([
        fixture.get(f"{side}_slug"),
        fixture.get(f"{side}_team_slug"),
    ])

    for value in candidates:
        if isinstance(value, str) and value.strip():
            return value.strip()

    # Never derive a team slug from the match URL.
    return None


def get_competition(fixture: dict) -> str:
    value = (
        fixture.get("competition")
        or fixture.get("league")
        or ""
    )

    if isinstance(value, dict):
        return get_name(value)

    return str(value).strip()


def get_kickoff(fixture: dict) -> Optional[datetime]:
    return parse_datetime(
        fixture.get("time")
        or fixture.get("start_time")
        or fixture.get("date")
    )


# ============================================================
# 3. FIXTURE FILTERING
# ============================================================

def is_upcoming(
    fixture: dict,
    current: datetime
) -> bool:

    kickoff = get_kickoff(fixture)

    if kickoff is None:
        return False

    if not current < kickoff <= current + timedelta(
        hours=UPCOMING_HOURS
    ):
        return False

    status = str(
        fixture.get("status_text")
        or fixture.get("status")
        or ""
    ).casefold()

    excluded = (
        "postpon",
        "cancel",
        "finished",
        "complete",
        "live",
        "in progress",
        "abandon",
        "suspend",
    )

    if any(word in status for word in excluded):
        return False

    return True


# ============================================================
# 4. HISTORICAL MATCH EXTRACTION
# ============================================================

def extract_score(record: dict) -> tuple:
    home_score = to_float(record.get("home_score"))
    away_score = to_float(record.get("away_score"))

    score = record.get("score")

    if isinstance(score, dict):
        if home_score is None:
            home_score = to_float(
                score.get("home", score.get("home_score"))
            )

        if away_score is None:
            away_score = to_float(
                score.get("away", score.get("away_score"))
            )

    elif isinstance(score, str):
        match = re.search(
            r"(\d+)\s*[-:]\s*(\d+)",
            score
        )

        if match:
            if home_score is None:
                home_score = float(match.group(1))

            if away_score is None:
                away_score = float(match.group(2))

    return home_score, away_score


def is_finished(record: dict) -> bool:
    status = str(
        record.get("status")
        or record.get("status_text")
        or ""
    ).casefold().strip()

    finished_values = {
        "ft",
        "aet",
        "pen",
        "finished",
        "complete",
        "completed",
        "ended",
        "final",
    }

    if status in finished_values:
        return True

    return any(
        word in status
        for word in ("finished", "completed", "ended")
    ) or record.get("is_finished") is True


def extract_history_records(
    payload: Any
) -> list:

    records = []
    visited = set()

    def walk(node: Any, depth: int = 0):

        if depth > 7:
            return

        if isinstance(node, (dict, list)):
            identity = id(node)

            if identity in visited:
                return

            visited.add(identity)

        if isinstance(node, dict):

            home = get_name(
                node.get("home")
                or node.get("home_team")
            )

            away = get_name(
                node.get("away")
                or node.get("away_team")
            )

            home_score, away_score = extract_score(node)

            if (
                home
                and away
                and home_score is not None
                and away_score is not None
            ):
                row = dict(node)

                row["_home"] = home
                row["_away"] = away
                row["_home_score"] = home_score
                row["_away_score"] = away_score

                records.append(row)

            for value in node.values():
                if isinstance(value, (dict, list)):
                    walk(value, depth + 1)

        elif isinstance(node, list):

            for item in node:
                walk(item, depth + 1)

    walk(payload)

    unique = {}

    for row in records:

        identity = str(
            row.get("id")
            or row.get("url")
            or (
                row["_home"]
                + row["_away"]
                + str(row["_home_score"])
                + str(row["_away_score"])
                + str(row.get("time", row.get("date", "")))
            )
        )

        unique[identity] = row

    return list(unique.values())


# ============================================================
# 5. TEAM HISTORY
# ============================================================

def fetch_team_history(
    client: SportScoreClient,
    sport: str,
    fixture: dict,
    side: str,
) -> tuple:

    slug = get_team_slug(fixture, side)

    if not slug:
        return [], f"{side}: takım slug bilgisi bulunamadı"

    try:
        payload = client.get_team_matches(
            sport=sport,
            slug=slug,
            limit=MAX_HISTORY_PER_TEAM
        )

    except Exception as exc:
        return [], (
            f"{side}: API hatası "
            f"{type(exc).__name__}: {exc}"
        )

    records = extract_history_records(payload)

    target = normalize_name(
        get_team_name(fixture, side)
    )

    current = now_local()
    selected = []

    for row in records:

        home = normalize_name(row["_home"])
        away = normalize_name(row["_away"])

        if target not in (home, away):
            continue

        if not is_finished(row):
            continue

        dt = parse_datetime(
            row.get("time")
            or row.get("date")
            or row.get("start_time")
        )

        if dt is None or dt >= current:
            continue

        row["_datetime"] = dt

        selected.append(row)

    selected.sort(
        key=lambda item: item["_datetime"],
        reverse=True
    )

    selected = selected[:MAX_HISTORY_PER_TEAM]

    return selected, (
        f"{side}: {len(selected)} doğrulanabilir geçmiş maç"
    )


# ============================================================
# 6. DATA QUALITY
# ============================================================

def calculate_quality(
    fixture: dict,
    home_history: list,
    away_history: list,
) -> tuple:

    parts = {}
    current = now_local()
    kickoff = get_kickoff(fixture)

    parts["fixture_time"] = (
        15
        if kickoff
        and current < kickoff <= current + timedelta(
            hours=UPCOMING_HOURS
        )
        else 0
    )

    parts["fixture_identity"] = (
        10
        if (
            get_team_name(fixture, "home")
            and get_team_name(fixture, "away")
            and get_competition(fixture)
        )
        else 0
    )

    parts["history_sample"] = min(
        30,
        int(
            (
                min(len(home_history), 10)
                + min(len(away_history), 10)
            ) * 1.5
        )
    )

    all_history = home_history + away_history

    fresh_count = sum(
        1
        for row in all_history
        if (
            current - row["_datetime"]
        ).days <= 180
    )

    parts["history_freshness"] = min(
        15,
        int(fresh_count * 0.75)
    )

    if home_history and away_history:

        balance = (
            min(len(home_history), len(away_history))
            / max(len(home_history), len(away_history))
        )

        parts["sample_balance"] = int(
            10 * balance
        )

    else:
        parts["sample_balance"] = 0

    plausible = all(
        (
            0 <= row["_home_score"] <= 250
            and 0 <= row["_away_score"] <= 250
        )
        for row in all_history
    )

    parts["score_consistency"] = (
        10 if plausible and all_history else 0
    )

    # No second independent data provider is integrated.
    # Therefore independent verification receives zero points.
    parts["independent_verification"] = 0

    total = min(100, sum(parts.values()))

    return total, parts


# ============================================================
# 7. RECENCY-WEIGHTED TEAM STATISTICS
# ============================================================

def calculate_team_rates(
    history: list,
    team_name: str,
) -> dict:

    target = normalize_name(team_name)

    scored = []
    conceded = []
    weights = []

    home_scored = []
    home_conceded = []
    away_scored = []
    away_conceded = []

    current = now_local()

    for row in history:

        is_home = (
            normalize_name(row["_home"]) == target
        )

        if is_home:
            gf = row["_home_score"]
            ga = row["_away_score"]
        else:
            gf = row["_away_score"]
            ga = row["_home_score"]

        age_days = max(
            0,
            (current - row["_datetime"]).days
        )

        weight = math.exp(
            -age_days / 120.0
        )

        scored.append(float(gf))
        conceded.append(float(ga))
        weights.append(weight)

        if is_home:
            home_scored.append(float(gf))
            home_conceded.append(float(ga))
        else:
            away_scored.append(float(gf))
            away_conceded.append(float(ga))

    if not weights:
        return {}

    weights = np.asarray(
        weights,
        dtype=float
    )

    weights /= weights.sum()

    result = {
        "scored": float(
            np.average(scored, weights=weights)
        ),
        "conceded": float(
            np.average(conceded, weights=weights)
        ),
        "sample_size": len(history),
    }

    if home_scored:
        result["home_scored"] = float(
            np.mean(home_scored)
        )

        result["home_conceded"] = float(
            np.mean(home_conceded)
        )

    if away_scored:
        result["away_scored"] = float(
            np.mean(away_scored)
        )

        result["away_conceded"] = float(
            np.mean(away_conceded)
        )

    return result


# ============================================================
# 8. FOOTBALL MODEL
# ============================================================

def football_expected_goals(
    fixture: dict,
    home_history: list,
    away_history: list,
) -> tuple:

    home_name = get_team_name(fixture, "home")
    away_name = get_team_name(fixture, "away")

    home = calculate_team_rates(
        home_history,
        home_name
    )

    away = calculate_team_rates(
        away_history,
        away_name
    )

    if not home or not away:
        raise ValueError(
            "Futbol için yeterli geçmiş veri bulunamadı."
        )

    home_attack = home.get(
        "home_scored",
        home["scored"]
    )

    home_defence = home.get(
        "home_conceded",
        home["conceded"]
    )

    away_attack = away.get(
        "away_scored",
        away["scored"]
    )

    away_defence = away.get(
        "away_conceded",
        away["conceded"]
    )

    reference = max(
        0.5,
        (home["scored"] + away["scored"]) / 2
    )

    lambda_home = (
        home_attack
        * away_defence
        / reference
        * 1.08
    )

    lambda_away = (
        away_attack
        * home_defence
        / reference
        * 0.92
    )

    return (
        float(np.clip(lambda_home, 0.15, 4.5)),
        float(np.clip(lambda_away, 0.15, 4.5))
    )


def football_model(
    lambda_home: float,
    lambda_away: float,
    seed: int,
) -> dict:

    rng = np.random.default_rng(seed)

    home = rng.poisson(
        lambda_home,
        MONTE_CARLO_N
    )

    away = rng.poisson(
        lambda_away,
        MONTE_CARLO_N
    )

    total = home + away
    margin = home - away

    outcomes = np.where(
        margin > 0,
        0,
        np.where(margin == 0, 1, 2)
    )

    probabilities = {
        "home_win": float(np.mean(margin > 0)),
        "draw": float(np.mean(margin == 0)),
        "away_win": float(np.mean(margin < 0)),

        "over_1_5": float(np.mean(total >= 2)),
        "over_2_5": float(np.mean(total >= 3)),
        "over_3_5": float(np.mean(total >= 4)),

        "under_2_5": float(np.mean(total <= 2)),

        "btts_yes": float(
            np.mean((home > 0) & (away > 0))
        ),

        "home_minus_1_5": float(
            np.mean(margin >= 2)
        ),

        "away_plus_1_5": float(
            np.mean(margin <= 1)
        ),
    }

    bootstrap_counts = rng.multinomial(
        1000,
        [
            probabilities["home_win"],
            probabilities["draw"],
            probabilities["away_win"],
        ],
        size=BOOTSTRAP_N
    )

    bootstrap = bootstrap_counts / 1000.0

    bootstrap_ci = {}

    for index, key in enumerate(
        ("home_win", "draw", "away_win")
    ):

        bootstrap_ci[key] = [
            float(np.quantile(bootstrap[:, index], 0.025)),
            float(np.quantile(bootstrap[:, index], 0.975)),
        ]

    stress_home = rng.poisson(
        max(0.05, lambda_home * 0.85),
        STRESS_TEST_N
    )

    stress_away = rng.poisson(
        max(0.05, lambda_away * 1.15),
        STRESS_TEST_N
    )

    return {
        "probabilities": probabilities,
        "bootstrap_95_ci": bootstrap_ci,

        "expected_home_goals": float(np.mean(home)),
        "expected_away_goals": float(np.mean(away)),
        "expected_total_goals": float(np.mean(total)),

        "stress_home_or_draw": float(
            np.mean(stress_home >= stress_away)
        ),

        "simulation_count": MONTE_CARLO_N,
        "stress_test_count": STRESS_TEST_N,
        "bootstrap_count": BOOTSTRAP_N,
    }


# ============================================================
# 9. BASKETBALL MODEL
# ============================================================

def basketball_expected_points(
    fixture: dict,
    home_history: list,
    away_history: list,
) -> tuple:

    home_name = get_team_name(fixture, "home")
    away_name = get_team_name(fixture, "away")

    home = calculate_team_rates(
        home_history,
        home_name
    )

    away = calculate_team_rates(
        away_history,
        away_name
    )

    if not home or not away:
        raise ValueError(
            "Basketbol için yeterli geçmiş veri bulunamadı."
        )

    mean_home = (
        home["scored"] * 0.55
        + away["conceded"] * 0.45
        + 2.0
    )

    mean_away = (
        away["scored"] * 0.55
        + home["conceded"] * 0.45
    )

    home_scores = []
    away_scores = []

    home_target = normalize_name(home_name)
    away_target = normalize_name(away_name)

    for row in home_history:

        if normalize_name(row["_home"]) == home_target:
            home_scores.append(row["_home_score"])
        else:
            home_scores.append(row["_away_score"])

    for row in away_history:

        if normalize_name(row["_home"]) == away_target:
            away_scores.append(row["_home_score"])
        else:
            away_scores.append(row["_away_score"])

    sd_home = (
        float(np.std(home_scores, ddof=1))
        if len(home_scores) > 1
        else 12.0
    )

    sd_away = (
        float(np.std(away_scores, ddof=1))
        if len(away_scores) > 1
        else 12.0
    )

    sd_home = max(8.0, sd_home)
    sd_away = max(8.0, sd_away)

    score_sd = math.sqrt(
        sd_home ** 2 + sd_away ** 2
    ) / math.sqrt(2)

    return (
        float(np.clip(mean_home, 50, 160)),
        float(np.clip(mean_away, 50, 160)),
        float(max(5.0, score_sd))
    )


def basketball_model(
    mean_home: float,
    mean_away: float,
    score_sd: float,
    seed: int,
) -> dict:

    rng = np.random.default_rng(seed)

    home = np.rint(
        rng.normal(
            mean_home,
            score_sd,
            MONTE_CARLO_N
        )
    )

    away = np.rint(
        rng.normal(
            mean_away,
            score_sd,
            MONTE_CARLO_N
        )
    )

    home = np.maximum(home, 0)
    away = np.maximum(away, 0)

    margin = home - away
    total = home + away

    home_win = float(np.mean(margin > 0))
    tie = float(np.mean(margin == 0))
    away_win = float(np.mean(margin < 0))

    probabilities = {
        "home_win_regulation": home_win,
        "regulation_tie": tie,
        "away_win_regulation": away_win,

        "over_200_5": float(np.mean(total > 200.5)),
        "over_210_5": float(np.mean(total > 210.5)),
        "over_220_5": float(np.mean(total > 220.5)),
        "under_220_5": float(np.mean(total < 220.5)),

        "home_minus_5_5": float(np.mean(margin > 5.5)),
        "away_plus_5_5": float(np.mean(margin < 5.5)),
    }

    bootstrap_counts = rng.multinomial(
        1000,
        [home_win, tie, away_win],
        size=BOOTSTRAP_N
    )

    bootstrap = bootstrap_counts / 1000.0

    bootstrap_ci = {}

    for index, key in enumerate(
        (
            "home_win_regulation",
            "regulation_tie",
            "away_win_regulation",
        )
    ):

        bootstrap_ci[key] = [
            float(np.quantile(bootstrap[:, index], 0.025)),
            float(np.quantile(bootstrap[:, index], 0.975)),
        ]

    stress_home = rng.normal(
        mean_home - 3,
        score_sd,
        STRESS_TEST_N
    )

    stress_away = rng.normal(
        mean_away + 3,
        score_sd,
        STRESS_TEST_N
    )

    return {
        "probabilities": probabilities,
        "bootstrap_95_ci": bootstrap_ci,

        "expected_home_points": float(np.mean(home)),
        "expected_away_points": float(np.mean(away)),
        "expected_total_points": float(np.mean(total)),

        "margin_5th_percentile": float(
            np.quantile(margin, 0.05)
        ),

        "margin_95th_percentile": float(
            np.quantile(margin, 0.95)
        ),

        "stress_home_win": float(
            np.mean(stress_home > stress_away)
        ),

        "simulation_count": MONTE_CARLO_N,
        "stress_test_count": STRESS_TEST_N,
        "bootstrap_count": BOOTSTRAP_N,
    }


# ============================================================
# 10. AI ANALYSIS
# ============================================================

def call_gemini(prompt: str) -> tuple:

    if not GEMINI_API_KEY:
        return None, "GEMINI_API_KEY bulunamadı."

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/{GEMINI_MODEL}:generateContent"
    )

    try:
        response = SESSION.post(
            url,
            params={"key": GEMINI_API_KEY},
            json={
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "temperature": 0.2,
                    "maxOutputTokens": 2000,
                },
            },
            timeout=HTTP_TIMEOUT
        )

        response.raise_for_status()
        data = response.json()

        result = (
            data["candidates"][0]["content"]["parts"][0]["text"]
        )

        return result, None

    except Exception as exc:
        return None, (
            f"Gemini hatası: {type(exc).__name__}: {exc}"
        )


def call_openrouter(prompt: str) -> tuple:

    if not OPENROUTER_API_KEY:
        return None, "OPENROUTER_API_KEY bulunamadı."

    try:
        response = SESSION.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "HTTP-Referer": (
                    "https://github.com/yusuftaskin0/Para-Kazanma"
                ),
                "X-Title": "Quantitative Risk Engine",
            },
            json={
                "model": OPENROUTER_MODEL,
                "messages": [{
                    "role": "user",
                    "content": prompt,
                }],
                "temperature": 0.1,
            },
            timeout=HTTP_TIMEOUT
        )

        response.raise_for_status()
        data = response.json()

        result = data["choices"][0]["message"]["content"]

        return result, None

    except Exception as exc:
        return None, (
            f"OpenRouter hatası: {type(exc).__name__}: {exc}"
        )


# ============================================================
# 11. MEMORY AND PREDICTION TRACKING
# ============================================================

def load_memory() -> dict:

    if not MEMORY_PATH.exists():
        return {
            "version": 1,
            "runs": 0,
            "last_run": None,
        }

    try:
        data = json.loads(
            MEMORY_PATH.read_text(encoding="utf-8")
        )

        if isinstance(data, dict):
            return data

    except (OSError, json.JSONDecodeError):
        backup = MEMORY_PATH.with_name(
            f"memory_corrupt_{int(time.time())}.json"
        )

        try:
            MEMORY_PATH.replace(backup)
        except OSError:
            pass

    return {
        "version": 1,
        "runs": 0,
        "last_run": None,
        "warning": "Önceki hafıza okunamadı.",
    }


def save_memory(memory: dict) -> None:

    temporary = MEMORY_PATH.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(
            memory,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    temporary.replace(MEMORY_PATH)


def save_prediction(
    fixture: dict,
    sport: str,
    quality: int,
    model_result: dict,
) -> None:

    kickoff = get_kickoff(fixture)

    if kickoff is None or kickoff <= now_local():
        return

    fixture_id = str(
        fixture.get("id")
        or fixture.get("url")
        or ""
    )

    if not fixture_id:
        return

    if PREDICTIONS_PATH.exists():

        try:
            with PREDICTIONS_PATH.open(
                "r",
                encoding="utf-8"
            ) as handle:

                for line in handle:

                    try:
                        old = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    if (
                        old.get("fixture_id") == fixture_id
                        and old.get("sport") == sport
                    ):
                        return

        except OSError:
            pass

    record = {
        "record_type": "locked_pre_match_forecast",
        "created_at": now_local().isoformat(),
        "kickoff": kickoff.isoformat(),
        "fixture_id": fixture_id,
        "sport": sport,
        "home": get_team_name(fixture, "home"),
        "away": get_team_name(fixture, "away"),
        "competition": get_competition(fixture),
        "quality": quality,
        "model": model_result,
        "odds": None,
        "odds_note": (
            "Misli oranı sağlanmadı. EV hesaplanmadı."
        ),
    }

    with PREDICTIONS_PATH.open(
        "a",
        encoding="utf-8"
    ) as handle:

        handle.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )


# ============================================================
# 12. TELEGRAM
# ============================================================

def send_telegram(message: str) -> Optional[str]:

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return "Telegram bilgileri eksik; gönderim yapılmadı."

    chunks = []

    while message:

        if len(message) <= 3900:
            chunks.append(message)
            break

        cut = message.rfind("\n", 0, 3900)

        if cut < 1000:
            cut = 3900

        chunks.append(message[:cut])
        message = message[cut:].lstrip()

    try:
        for chunk in chunks:

            response = SESSION.post(
                (
                    "https://api.telegram.org/"
                    f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
                ),
                json={
                    "chat_id": TELEGRAM_CHAT_ID,
                    "text": chunk,
                    "disable_web_page_preview": True,
                },
                timeout=HTTP_TIMEOUT
            )

            response.raise_for_status()

            if not response.json().get("ok"):
                raise RuntimeError(
                    "Telegram API mesajı kabul etmedi."
                )

        return None

    except Exception as exc:
        return (
            f"Telegram hatası: {type(exc).__name__}: {exc}"
        )


# ============================================================
# 13. REPORT FORMATTING
# ============================================================

def format_analysis(
    fixture: dict,
    sport: str,
    quality: int,
    quality_parts: dict,
    notes: list,
    model_result: Optional[dict],
) -> str:

    kickoff = get_kickoff(fixture)

    lines = [
        f"## {get_team_name(fixture, 'home')} - "
        f"{get_team_name(fixture, 'away')}",

        f"- Branş: {sport}",
        f"- Lig: {get_competition(fixture) or 'Bilinmiyor'}",

        (
            "- Başlangıç: "
            + (
                kickoff.strftime("%d.%m.%Y %H:%M %Z")
                if kickoff
                else "Bilinmiyor"
            )
        ),

        f"- Veri kalitesi: {quality}/100",
        f"- Kalite ayrıntısı: {json.dumps(quality_parts)}",
    ]

    if notes:
        lines.append(
            "- Veri notları: " + " | ".join(notes)
        )

    if quality < QUALITY_THRESHOLD:

        lines.append(
            "- SONUÇ: Veri kalitesi eşik altında. "
            "Model tahmini ve bahis seçimi yapılmadı."
        )

        return "\n".join(lines)

    if not model_result:

        lines.append(
            "- SONUÇ: Model üretilemedi."
        )

        return "\n".join(lines)

    probabilities = model_result.get(
        "probabilities",
        {}
    )

    lines.append(
        f"- Model: {model_result.get('model_name')}"
    )

    for key, value in probabilities.items():

        lines.append(
            f"- {key}: %{value * 100:.2f}"
        )

    for key, value in model_result.items():

        if key in ("probabilities", "model_name"):
            continue

        if isinstance(value, (int, float)):
            lines.append(
                f"- {key}: {value:.3f}"
            )

    lines.append(
        "- Oran bilgisi bulunmadığından EV ve değer bahsi "
        "hesaplanmadı."
    )

    lines.append(
        "- Bu olasılıklar garanti değildir."
    )

    return "\n".join(lines)


# ============================================================
# 14. MATCH ANALYSIS
# ============================================================

def analyze_match(
    client: SportScoreClient,
    sport: str,
    fixture: dict,
    seed: int,
) -> str:

    home_history, home_note = fetch_team_history(
        client,
        sport,
        fixture,
        "home"
    )

    away_history, away_note = fetch_team_history(
        client,
        sport,
        fixture,
        "away"
    )

    notes = [
        home_note,
        away_note,
    ]

    quality, quality_parts = calculate_quality(
        fixture,
        home_history,
        away_history
    )

    model_result = None

    if quality >= QUALITY_THRESHOLD:

        if sport == "football":

            lambda_home, lambda_away = football_expected_goals(
                fixture,
                home_history,
                away_history
            )

            model_result = football_model(
                lambda_home,
                lambda_away,
                seed
            )

            model_result["model_name"] = (
                "Recency-weighted venue-adjusted Poisson"
            )

            model_result["lambda_home"] = lambda_home
            model_result["lambda_away"] = lambda_away

        elif sport == "basketball":

            mean_home, mean_away, score_sd = (
                basketball_expected_points(
                    fixture,
                    home_history,
                    away_history
                )
            )

            model_result = basketball_model(
                mean_home,
                mean_away,
                score_sd,
                seed
            )

            model_result["model_name"] = (
                "Historical scoring normal simulation"
            )

            model_result["mean_home"] = mean_home
            model_result["mean_away"] = mean_away

        else:
            raise ValueError(
                f"Desteklenmeyen spor: {sport}"
            )

        save_prediction(
            fixture,
            sport,
            quality,
            model_result
        )

    return format_analysis(
        fixture,
        sport,
        quality,
        quality_parts,
        notes,
        model_result
    )


# ============================================================
# 15. MAIN
# ============================================================

def main() -> int:

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    current = now_local()

    report_lines = [
        "# QUANTITATIVE RISK ENGINE V7.1",

        f"- Tarih: {current.strftime('%d.%m.%Y %H:%M:%S %Z')}",

        f"- Monte Carlo: {MONTE_CARLO_N:,}",

        f"- Stres testi: {STRESS_TEST_N:,}",

        f"- Bootstrap: {BOOTSTRAP_N:,}",

        (
            "- Veri kalitesi eşiği: "
            f"{QUALITY_THRESHOLD}/100"
        ),

        (
            "- Önemli: Oran verilmeden EV ve bahis önerisi "
            "hesaplanmaz."
        ),
    ]

    errors = []
    fixture_sets = {}

    client = SportScoreClient(
        timeout=HTTP_TIMEOUT
    )

    try:

        # Fetch each sport independently.
        for sport in ("football", "basketball"):

            try:
                fixtures = client.get_matches(
                    sport=sport,
                    limit=MAX_FIXTURES_PER_SPORT
                )

                upcoming = [
                    fixture
                    for fixture in fixtures
                    if is_upcoming(fixture, current)
                ]

                fixture_sets[sport] = upcoming[
                    :MAX_DETAIL_REQUESTS_PER_SPORT
                ]

                report_lines.append(
                    f"\n## {sport.upper()}: "
                    f"{len(upcoming)} yaklaşan maç; "
                    f"{len(fixture_sets[sport])} maç incelenecek."
                )

            except Exception as exc:

                fixture_sets[sport] = []

                errors.append(
                    f"{sport} fikstür hatası: "
                    f"{type(exc).__name__}: {exc}"
                )

        # Analyze football and basketball separately.
        for sport in ("football", "basketball"):

            for index, fixture in enumerate(
                fixture_sets.get(sport, [])
            ):

                try:

                    seed = (
                        RNG_SEED
                        + index
                        + (
                            10_000
                            if sport == "basketball"
                            else 0
                        )
                    )

                    result = analyze_match(
                        client,
                        sport,
                        fixture,
                        seed
                    )

                    report_lines.extend([
                        "",
                        result,
                    ])

                except Exception as exc:

                    errors.append(
                        f"{sport} analiz hatası: "
                        f"{type(exc).__name__}: {exc}"
                    )

        if not any(fixture_sets.values()):

            report_lines.append(
                "\nAnaliz penceresinde uygun maç bulunamadı "
                "veya fikstür verisi alınamadı."
            )

        if errors:

            report_lines.append(
                "\n## HATALAR"
            )

            report_lines.extend(
                f"- {error}"
                for error in errors
            )

        report = "\n".join(report_lines)

        report_path = REPORT_DIR / (
            f"report_{current.strftime('%Y%m%d_%H%M%S')}.md"
        )

        report_path.write_text(
            report,
            encoding="utf-8"
        )

        # Gemini analysis.
        if PROMPT_PATH.exists():

            prompt_template = PROMPT_PATH.read_text(
                encoding="utf-8"
            )

        else:

            prompt_template = (
                "Nicel spor analisti olarak raporu eleştir. "
                "Eksik veriyi uydurma."
            )

        ai_prompt = (
            prompt_template
            + "\n\n"
            + "Aşağıdaki raporu değerlendir. "
            + "Yeni oran veya olasılık uydurma. "
            + "Kesin kazanç iddiasında bulunma.\n\n"
            + report[:24000]
        )

        gemini_result, gemini_error = call_gemini(
            ai_prompt
        )

        if gemini_error:
            errors.append(gemini_error)

        if gemini_result:

            report += (
                "\n\n## GEMINI DEĞERLENDİRMESİ\n"
                + gemini_result
            )

            critic_prompt = (
                "Aşağıdaki değerlendirmeyi metodolojik açıdan "
                "eleştir. Veri doğrulaması yaptığını iddia etme. "
                "Hataları ve belirsizlikleri belirt.\n\n"
                + gemini_result[:14000]
            )

            critic_result, critic_error = call_openrouter(
                critic_prompt
            )

            if critic_error:
                errors.append(critic_error)

            if critic_result:

                report += (
                    "\n\n## OPENROUTER ELEŞTİRİSİ\n"
                    "(Bu bağımsız veri doğrulaması değildir.)\n"
                    + critic_result
                )

        if errors:

            report += (
                "\n\n## EK HATALAR\n"
                + "\n".join(
                    f"- {error}"
                    for error in errors
                )
            )

        report_path.write_text(
            report,
            encoding="utf-8"
        )

        telegram_error = send_telegram(report)

        if telegram_error:
            print(
                telegram_error,
                file=sys.stderr
            )

        # Update persistent run memory.
        memory = load_memory()

        memory["runs"] = int(
            memory.get("runs", 0)
        ) + 1

        memory["last_run"] = current.isoformat()

        memory["last_report"] = str(
            report_path.relative_to(ROOT)
        )

        memory["last_fixture_count"] = sum(
            len(items)
            for items in fixture_sets.values()
        )

        memory["last_error_count"] = (
            len(errors)
            + (1 if telegram_error else 0)
        )

        save_memory(memory)

        print(report)

        return (
            1
            if errors or telegram_error
            else 0
        )

    except Exception as exc:

        error_report = (
            "# QUANTITATIVE RISK ENGINE V7.1 - KRİTİK HATA\n\n"
            f"{type(exc).__name__}: {exc}"
        )

        failure_path = REPORT_DIR / (
            f"failure_{now_local().strftime('%Y%m%d_%H%M%S')}.md"
        )

        failure_path.write_text(
            error_report,
            encoding="utf-8"
        )

        send_telegram(error_report)

        print(
            error_report,
            file=sys.stderr
        )

        return 1

    finally:

        client.close()
        SESSION.close()


if __name__ == "__main__":
    raise SystemExit(main())
