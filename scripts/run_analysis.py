from __future__ import annotations

import json
import math
import os
import re
import time
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import numpy as np
import requests

from sportscore_client import SportScoreClient, SportScoreError


# ============================================================
# QUANTITATIVE RISK ENGINE V7.1
#
# - Python istatistik motoru
# - Futbol: temel Poisson modeli
# - Basketbol: temel skor dağılımı modeli
# - Monte Carlo: 500.000 tekrar
# - Stres testi: 250.000 tekrar
# - Bootstrap: 50.000 tekrar
# - Gemini: birincil AI değerlendirmesi
# - OpenRouter: ikincil AI eleştirisi
# - Telegram ve Markdown raporları
# - Tahmin geçmişi ve kalıcı hafıza
#
# ÖNEMLİ:
# Bu kod, mevcut veri kaynağının sağlamadığı xG, PPDA,
# sakatlık, kesin kadro, oyuncu rotasyonu veya bağımsız
# veri doğrulaması varmış gibi davranmaz.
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

RANDOM_SEED = int(
    os.getenv("ENGINE_RANDOM_SEED", "731")
)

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

rng = np.random.default_rng(RANDOM_SEED)

HTTP = requests.Session()
HTTP.headers.update({
    "User-Agent": f"QuantitativeRiskEngine/{ENGINE_VERSION}",
    "Accept": "application/json",
})


# ============================================================
# GENEL YARDIMCILAR
# ============================================================

def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso() -> str:
    return utc_now().isoformat()


def safe_text(value: Any, default: str = "Bilinmiyor") -> str:
    if value is None:
        return default

    if isinstance(value, dict):
        for key in ("name", "team_name", "title", "display_name"):
            if value.get(key):
                return str(value[key]).strip()

        return default

    result = str(value).strip()

    return result if result else default


def normalize_name(value: Any) -> str:
    text = safe_text(value, "").lower()

    text = re.sub(r"[^a-z0-9ğüşöçıİ\s-]", "", text)

    return re.sub(r"\s+", " ", text).strip()


def safe_float(value: Any) -> Optional[float]:
    try:
        if value is None:
            return None

        result = float(value)

        if not math.isfinite(result):
            return None

        return result

    except (TypeError, ValueError):
        return None


def safe_int(value: Any) -> Optional[int]:
    number = safe_float(value)

    if number is None:
        return None

    if not number.is_integer():
        return None

    return int(number)


def parse_datetime(value: Any) -> Optional[datetime]:
    if not value:
        return None

    try:
        text = str(value).strip()

        if text.endswith("Z"):
            text = text[:-1] + "+00:00"

        parsed = datetime.fromisoformat(text)

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.astimezone(timezone.utc)

    except (TypeError, ValueError):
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

    return text[:1000]


def log(message: str) -> None:
    print(
        f"[{utc_now().strftime('%Y-%m-%d %H:%M:%S UTC')}] "
        f"{redact_secrets(message)}",
        flush=True
    )


def load_prompt() -> str:
    if not PROMPT_FILE.exists():
        return (
            "İstatistiksel raporu değerlendir. "
            "Eksik verileri uydurma. "
            "Python hesaplamalarını değiştirme."
        )

    try:
        return PROMPT_FILE.read_text(encoding="utf-8")

    except OSError as exc:
        log(f"Prompt dosyası okunamadı: {exc}")
        return ""


# ============================================================
# SPORTScore VERİ NORMALİZASYONU
# ============================================================

def extract_team_slug(match: dict, side: str) -> Optional[str]:
    possible_keys = [
        f"{side}_slug",
        f"{side}Slug",
    ]

    for key in possible_keys:
        value = match.get(key)

        if value:
            return str(value).strip()

    team = match.get(side)

    if isinstance(team, dict):
        for key in ("slug", "team_slug", "id"):
            if team.get(key):
                return str(team[key]).strip()

    return None


def extract_team_name(match: dict, side: str) -> str:
    possible_keys = [
        side,
        f"{side}_name",
        f"{side}Name",
    ]

    for key in possible_keys:
        value = match.get(key)

        if value:
            return safe_text(value)

    return "Bilinmiyor"


def extract_score(match: dict, side: str) -> Optional[int]:
    possible_keys = [
        f"{side}_score",
        f"score_{side}",
        f"{side}Score",
    ]

    for key in possible_keys:
        if key in match:
            value = safe_int(match.get(key))

            if value is not None:
                return value

    scores = match.get("scores")

    if isinstance(scores, dict):
        for key in (side, f"{side}_score"):
            if key in scores:
                value = safe_int(scores.get(key))

                if value is not None:
                    return value

    return None


def is_finished_match(match: dict) -> bool:
    status = str(
        match.get("status")
        or match.get("status_text")
        or ""
    ).lower()

    finished_values = (
        "finished",
        "ended",
        "complete",
        "completed",
        "ft",
        "after overtime",
        "aet",
        "final",
    )

    return any(
        value in status
        for value in finished_values
    )


def parse_match_history(
    response: Any,
    target_team_name: str,
    target_slug: Optional[str],
) -> list[dict]:
    """
    Takım API yanıtındaki maçları bulur.

    Takımın hangi tarafta oynadığını isim veya slug
    üzerinden belirlemeye çalışır.

    Takım kimliği belirlenemeyen maçlar kullanılmaz.
    """

    records: list[dict] = []
    visited: set[int] = set()

    target_name = normalize_name(target_team_name)
    target_slug_normalized = normalize_name(target_slug or "")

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

        home_score = extract_score(node, "home")
        away_score = extract_score(node, "away")

        home_name = extract_team_name(node, "home")
        away_name = extract_team_name(node, "away")

        home_slug = extract_team_slug(node, "home")
        away_slug = extract_team_slug(node, "away")

        has_scores = (
            home_score is not None
            and away_score is not None
        )

        if has_scores and is_finished_match(node):
            home_match = (
                normalize_name(home_name) == target_name
                or (
                    target_slug_normalized
                    and normalize_name(home_slug)
                    == target_slug_normalized
                )
            )

            away_match = (
                normalize_name(away_name) == target_name
                or (
                    target_slug_normalized
                    and normalize_name(away_slug)
                    == target_slug_normalized
                )
            )

            if home_match and not away_match:
                records.append({
                    "scored": home_score,
                    "conceded": away_score,
                    "date": parse_datetime(
                        node.get("time")
                        or node.get("date")
                        or node.get("start_time")
                    ),
                })

            elif away_match and not home_match:
                records.append({
                    "scored": away_score,
                    "conceded": home_score,
                    "date": parse_datetime(
                        node.get("time")
                        or node.get("date")
                        or node.get("start_time")
                    ),
                })

        for value in node.values():
            if isinstance(value, (dict, list)):
                walk(value)

    walk(response)

    # Aynı maçın birden fazla kez dönmesini engelle.
    unique: dict[tuple, dict] = {}

    for record in records:
        key = (
            record["scored"],
            record["conceded"],
            record["date"].isoformat()
            if record["date"] else None
        )

        unique[key] = record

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
) -> list[dict]:
    if not team_slug:
        return []

    try:
        response = client.get_team_matches(
            sport=sport,
            slug=team_slug,
            limit=20
        )

        return parse_match_history(
            response,
            team_name,
            team_slug
        )

    except (SportScoreError, ValueError) as exc:
        log(
            f"{team_name} geçmiş maçları alınamadı: {exc}"
        )
        return []

    except Exception as exc:
        log(
            f"{team_name} geçmiş maçlarında beklenmeyen hata: "
            f"{exc}"
        )
        return []


# ============================================================
# TAKIM İSTATİSTİKLERİ
# ============================================================

def weighted_mean(values: list[float]) -> Optional[float]:
    if not values:
        return None

    array = np.asarray(values, dtype=float)

    if array.size == 0:
        return None

    # En yeni maç daha yüksek ağırlık alır.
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
    }


# ============================================================
# VERİ KALİTESİ
# ============================================================

def calculate_data_quality(
    fixture: dict,
    home_stats: dict,
    away_stats: dict,
) -> tuple[int, list[str]]:
    """
    Veri kalitesi puanı.

    Bu puan bağımsız kaynak doğrulaması değildir.
    Tek veri sağlayıcısından gelen verinin kapsamını,
    örnek sayısını ve tutarlılığını ölçer.
    """

    score = 0
    notes: list[str] = []

    home_count = home_stats["matches"]
    away_count = away_stats["matches"]

    # Geçmiş maç örnek büyüklüğü: 30 puan.
    if home_count >= 8:
        score += 15
    elif home_count >= 5:
        score += 11
    elif home_count >= 3:
        score += 6
    else:
        notes.append("Ev sahibi geçmiş maç örneği yetersiz.")

    if away_count >= 8:
        score += 15
    elif away_count >= 5:
        score += 11
    elif away_count >= 3:
        score += 6
    else:
        notes.append("Deplasman geçmiş maç örneği yetersiz.")

    # Skor bütünlüğü: 20 puan.
    if (
        home_stats["scored_mean"] is not None
        and home_stats["conceded_mean"] is not None
    ):
        score += 10
    else:
        notes.append("Ev sahibi skor verisi eksik.")

    if (
        away_stats["scored_mean"] is not None
        and away_stats["conceded_mean"] is not None
    ):
        score += 10
    else:
        notes.append("Deplasman skor verisi eksik.")

    # Maç bilgileri: 20 puan.
    if fixture.get("home_name") != "Bilinmiyor":
        score += 5
    else:
        notes.append("Ev sahibi takım adı eksik.")

    if fixture.get("away_name") != "Bilinmiyor":
        score += 5
    else:
        notes.append("Deplasman takım adı eksik.")

    if fixture.get("kickoff") is not None:
        score += 10
    else:
        notes.append("Başlama zamanı doğrulanamadı.")

    # Dağılım hesaplanabilirliği: 20 puan.
    if home_count >= 5:
        score += 5

    if away_count >= 5:
        score += 5

    if home_stats["scored_std"] is not None:
        score += 5

    if away_stats["scored_std"] is not None:
        score += 5

    # Tek sağlayıcı kullanıldığı için bağımsız doğrulama
    # puanı verilmez. Bu durum ayrıca raporlanır.
    notes.append(
        "Veri tek sağlayıcıdan geldi; bağımsız kaynak "
        "doğrulaması yapılmadı."
    )

    return min(score, 100), notes


# ============================================================
# FUTBOL MODELİ
# ============================================================

def poisson_probability(
    goals: np.ndarray,
    expected_goals: float
) -> np.ndarray:
    """
    Poisson olasılık kütle fonksiyonu.
    """

    lam = max(0.05, float(expected_goals))

    log_factorial = np.array([
        math.lgamma(int(goal) + 1)
        for goal in goals
    ])

    return np.exp(
        goals * math.log(lam)
        - lam
        - log_factorial
    )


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
            "Beklenen gol hesabı için yeterli takım verisi yok."
        )

    home_attack = home_stats["scored_mean"]
    home_defence = home_stats["conceded_mean"]

    away_attack = away_stats["scored_mean"]
    away_defence = away_stats["conceded_mean"]

    home_lambda = math.sqrt(
        max(0.05, home_attack)
        * max(0.05, away_defence)
    ) * 1.08

    away_lambda = math.sqrt(
        max(0.05, away_attack)
        * max(0.05, home_defence)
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

    home_win = np.mean(home_goals > away_goals)
    draw = np.mean(home_goals == away_goals)
    away_win = np.mean(home_goals < away_goals)

    total_goals = home_goals + away_goals

    btts = np.mean(
        (home_goals > 0) & (away_goals > 0)
    )

    over_15 = np.mean(total_goals >= 2)
    over_25 = np.mean(total_goals >= 3)
    over_35 = np.mean(total_goals >= 4)

    return {
        "home_win": float(home_win),
        "draw": float(draw),
        "away_win": float(away_win),
        "btts": float(btts),
        "over_15": float(over_15),
        "over_25": float(over_25),
        "over_35": float(over_35),
        "expected_total": float(np.mean(total_goals)),
        "home_goals_mean": float(np.mean(home_goals)),
        "away_goals_mean": float(np.mean(away_goals)),
        "home_goals_std": float(np.std(home_goals)),
        "away_goals_std": float(np.std(away_goals)),
    }


def football_stress_test(
    home_lambda: float,
    away_lambda: float,
) -> dict:
    """
    250.000 senaryoda iki takımın beklenen gol
    değerlerine bağımsız ±%15 şok uygulanır.

    Bu test, tüm olası model hatalarını kapsamaz.
    Yalnızca belirtilen lambda hassasiyetini ölçer.
    """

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

    stressed_home = rng.poisson(
        np.maximum(0.05, home_lambda * home_factor)
    )

    stressed_away = rng.poisson(
        np.maximum(0.05, away_lambda * away_factor)
    )

    return {
        "home_win": float(
            np.mean(stressed_home > stressed_away)
        ),
        "draw": float(
            np.mean(stressed_home == stressed_away)
        ),
        "away_win": float(
            np.mean(stressed_home < stressed_away)
        ),
    }


def football_bootstrap(
    home_stats: dict,
    away_stats: dict,
) -> dict:
    """
    Takımların gözlenen gol ve yenilen gol örneklerinden
    50.000 bootstrap örneklemi oluşturur.

    Bu yöntem gerçek maç sonucu garantisi veya
    bağımsız model doğrulaması değildir.
    """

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

    n_home = len(hs)
    n_away = len(aws)

    sampled_hs = rng.choice(
        hs,
        size=(BOOTSTRAP_RUNS, n_home),
        replace=True
    ).mean(axis=1)

    sampled_hc = rng.choice(
        hc,
        size=(BOOTSTRAP_RUNS, n_home),
        replace=True
    ).mean(axis=1)

    sampled_aws = rng.choice(
        aws,
        size=(BOOTSTRAP_RUNS, n_away),
        replace=True
    ).mean(axis=1)

    sampled_awc = rng.choice(
        awc,
        size=(BOOTSTRAP_RUNS, n_away),
        replace=True
    ).mean(axis=1)

    home_lambdas = np.sqrt(
        np.maximum(0.05, sampled_hs)
        * np.maximum(0.05, sampled_awc)
    ) * 1.08

    away_lambdas = np.sqrt(
        np.maximum(0.05, sampled_aws)
        * np.maximum(0.05, sampled_hc)
    ) / 1.08

    simulated_home = rng.poisson(
        np.clip(home_lambdas, 0.10, 5.0)
    )

    simulated_away = rng.poisson(
        np.clip(away_lambdas, 0.10, 5.0)
    )

    return {
        "home_win": float(
            np.mean(simulated_home > simulated_away)
        ),
        "draw": float(
            np.mean(simulated_home == simulated_away)
        ),
        "away_win": float(
            np.mean(simulated_home < simulated_away)
        ),
    }


# ============================================================
# BASKETBOL MODELİ
# ============================================================

def basketball_expected_points(
    home_stats: dict,
    away_stats: dict,
) -> tuple[float, float]:
    """
    Temel skor modeli.

    Pace, hücum verimliliği, savunma verimliliği,
    oyuncu rotasyonu, sakatlık ve back-to-back
    verileri mevcut modelde kullanılmamaktadır.
    """

    required = [
        home_stats["scored_mean"],
        home_stats["conceded_mean"],
        away_stats["scored_mean"],
        away_stats["conceded_mean"],
    ]

    if any(value is None for value in required):
        raise ValueError(
            "Beklenen basketbol skoru için yeterli veri yok."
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

    # Bu sonuç normal süre skorları için temel modeldir.
    # Uzatma süresi ayrı modellenmemektedir.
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
        "home_win": float(
            np.mean(home_scores > away_scores)
        ),
        "away_win": float(
            np.mean(away_scores > home_scores)
        ),
        "tie": float(
            np.mean(home_scores == away_scores)
        ),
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
            "Basketbol bootstrap için her takımda "
            "en az 3 gözlem gerekli."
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
        size=(BOOTSTRAP_RUNS, len(aws)),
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

    return {
        "home_win": float(
            np.mean(simulated_home > simulated_away)
        ),
        "away_win": float(
            np.mean(simulated_away > simulated_home)
        ),
        "tie": float(
            np.mean(simulated_home == simulated_away)
        ),
    }


# ============================================================
# MAÇ ANALİZİ
# ============================================================

def fixture_kickoff(match: dict) -> Optional[datetime]:
    return parse_datetime(
        match.get("time")
        or match.get("date")
        or match.get("start_time")
        or match.get("kickoff")
    )


def fixture_id(match: dict) -> str:
    raw = (
        match.get("id")
        or match.get("match_id")
        or match.get("url")
        or (
            str(match.get("home"))
            + "-"
            + str(match.get("away"))
            + "-"
            + str(match.get("time"))
        )
    )

    return hashlib.sha256(
        str(raw).encode("utf-8")
    ).hexdigest()[:24]


def prepare_fixture(match: dict, sport: str) -> dict:
    return {
        "id": fixture_id(match),
        "sport": sport,
        "home_name": extract_team_name(match, "home"),
        "away_name": extract_team_name(match, "away"),
        "home_slug": extract_team_slug(match, "home"),
        "away_slug": extract_team_slug(match, "away"),
        "competition": safe_text(
            match.get("competition")
            or match.get("league")
            or match.get("tournament"),
            "Bilinmiyor"
        ),
        "kickoff": fixture_kickoff(match),
        "url": match.get("url"),
    }


def analyze_match(
    client: SportScoreClient,
    raw_match: dict,
    sport: str,
) -> dict:
    fixture = prepare_fixture(raw_match, sport)

    if (
        fixture["home_name"] == "Bilinmiyor"
        or fixture["away_name"] == "Bilinmiyor"
    ):
        raise ValueError("Takım adları belirlenemedi.")

    home_history = fetch_team_history(
        client,
        sport,
        fixture["home_name"],
        fixture["home_slug"]
    )

    away_history = fetch_team_history(
        client,
        sport,
        fixture["away_name"],
        fixture["away_slug"]
    )

    home_stats = summarize_history(home_history)
    away_stats = summarize_history(away_history)

    quality, quality_notes = calculate_data_quality(
        fixture,
        home_stats,
        away_stats
    )

    result = {
        "fixture": {
            **fixture,
            "kickoff": (
                fixture["kickoff"].isoformat()
                if fixture["kickoff"] else None
            ),
        },
        "quality": quality,
        "quality_notes": quality_notes,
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
            f"Veri kalitesi {quality}/100; "
            f"gerekli eşik {MIN_DATA_QUALITY}/100."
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
            "Dixon-Coles düzeltmesi uygulanmadı.",
            "xG/xGA ve rakip gücü düzeltmesi kullanılmadı.",
            "Lig ortalamasıyla normalize edilmedi.",
            "Hakem, kadro ve sakatlık verileri kullanılmadı.",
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
            "Pace ve hücum/savunma verimliliği kullanılmadı.",
            "Oyuncu sakatlığı ve rotasyon verileri kullanılmadı.",
            "Dinlenme ve back-to-back verileri kullanılmadı.",
            "Uzatma süresi ayrıca modellenmedi.",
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

    result["decision"] = (
        "İSTATİSTİKSEL TAHMİN HAZIR"
    )

    return result


# ============================================================
# AI DEĞERLENDİRMELERİ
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

GÖREV VE SINIRLAR:

1. Python tarafından üretilen sayısal sonuçları değiştirme.
2. Olmayan veri, sakatlık, kadro veya oran uydurma.
3. Yapılmayan bir analizi yapılmış gibi gösterme.
4. Monte Carlo, stres testi ve bootstrap sonuçlarını
   birbirinden farklı yöntemler olarak değerlendir.
5. Veri kalitesi eşiğini geçemeyen maçı önerme.
6. Kullanıcı oran vermediyse beklenen değer veya
   bahis kârlılığı hesapladığını iddia etme.
7. İstatistiksel tahmin ile bahis önerisini ayır.
8. Belirsizlikleri ve model sınırlamalarını açıkça yaz.
9. Bu raporun tek veri sağlayıcısına dayandığını unutma.

PYTHON İSTATİSTİK RAPORU:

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

        text_parts = [
            part.get("text", "")
            for part in parts
            if isinstance(part, dict)
        ]

        answer = "\n".join(text_parts).strip()

        return answer or None

    except requests.RequestException as exc:
        log(f"Gemini bağlantı hatası: {exc}")
        return None

    except (ValueError, KeyError, TypeError) as exc:
        log(f"Gemini yanıtı okunamadı: {exc}")
        return None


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
Sen bağımsız bir istatistik raporu eleştirmenisin.

Aşağıdaki iki bölümü değerlendir:

A) Python istatistik raporu
B) Gemini değerlendirmesi

Amaç, Python hesaplamalarını yeniden üretmiş gibi
davranmak değil; rapordaki tutarsızlıkları, aşırı
iddiaları ve eksik açıklamaları bulmaktır.

Kurallar:
- Veri uydurma.
- Olmayan oran veya kadro bilgisi ekleme.
- Python sonuçlarını değiştirme.
- Gemini ile aynı fikirde olmayı bağımsız doğrulama sayma.
- Eksik veriyi açıkça belirt.
- Veri kalitesi eşiğinin altındaki maçı destekleme.
- Oran yoksa bahis değeri veya kârlılık iddiasında bulunma.
- Ücretsiz model kullanımı başarısız olursa bunu gizleme.

PROMPT KURALLARI:
{prompt}

PYTHON RAPORU:
{statistical_report}

GEMINI RAPORU:
{gemini_report or "Gemini yanıtı alınamadı."}

ÇIKTI:
1. Kritik hata veya tutarsızlıklar
2. Model sınırlamaları
3. Python raporuyla uyumlu noktalar
4. Doğrulanamayan iddialar
5. Genel güvenilirlik değerlendirmesi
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

        message = choices[0].get("message", {})

        answer = message.get("content")

        if isinstance(answer, list):
            answer = "\n".join(
                item.get("text", "")
                for item in answer
                if isinstance(item, dict)
            )

        if not isinstance(answer, str):
            return None

        return answer.strip() or None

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

    home = fixture["home_name"]
    away = fixture["away_name"]

    lines = [
        f"## {home} - {away}",
        "",
        f"- Spor: {fixture['sport']}",
        f"- Lig: {fixture['competition']}",
        f"- Başlama: {fixture['kickoff'] or 'Bilinmiyor'}",
        f"- Veri kalitesi: {result['quality']}/100",
        f"- Durum: {result['decision']}",
    ]

    if result["history"]:
        lines.extend([
            f"- Ev sahibi geçmiş maç: "
            f"{result['history']['home_matches']}",
            f"- Deplasman geçmiş maç: "
            f"{result['history']['away_matches']}",
        ])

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

    if result["monte_carlo"] is not None:
        mc = result["monte_carlo"]

        lines.extend([
            "",
            f"### Monte Carlo ({mc['runs']:,} tekrar)",
        ])

        if "home_win" in mc:
            lines.append(
                f"- Ev sahibi kazanır: {percentage(mc['home_win'])}"
            )

        if "draw" in mc:
            lines.append(
                f"- Beraberlik: {percentage(mc['draw'])}"
            )

        if "away_win" in mc:
            lines.append(
                f"- Deplasman kazanır: {percentage(mc['away_win'])}"
            )

        if "home_win_regulation" in mc:
            lines.extend([
                f"- Ev sahibi (normal süre): "
                f"{percentage(mc['home_win_regulation'])}",
                f"- Deplasman (normal süre): "
                f"{percentage(mc['away_win_regulation'])}",
                f"- Normal süre beraberliği: "
                f"{percentage(mc['tie_regulation'])}",
            ])

        if "btts" in mc:
            lines.extend([
                f"- Karşılıklı gol: {percentage(mc['btts'])}",
                f"- 1.5 üst: {percentage(mc['over_15'])}",
                f"- 2.5 üst: {percentage(mc['over_25'])}",
                f"- 3.5 üst: {percentage(mc['over_35'])}",
            ])

        if "total_mean" in mc:
            lines.append(
                f"- Ortalama toplam sayı: {mc['total_mean']:.2f}"
            )

    if result["stress_test"] is not None:
        stress = result["stress_test"]

        lines.extend([
            "",
            f"### Stres testi ({stress['runs']:,} senaryo)",
        ])

        for key, value in stress.items():
            if key == "runs":
                continue

            lines.append(
                f"- {key}: {percentage(value)}"
            )

    if result["bootstrap"] is not None:
        bootstrap = result["bootstrap"]

        lines.extend([
            "",
            f"### Bootstrap ({bootstrap['runs']:,} tekrar)",
        ])

        for key, value in bootstrap.items():
            if key == "runs":
                continue

            lines.append(
                f"- {key}: {percentage(value)}"
            )

    if result["quality_notes"]:
        lines.extend([
            "",
            "### Veri kalitesi notları",
        ])

        lines.extend(
            f"- {note}"
            for note in result["quality_notes"]
        )

    if result["limitations"]:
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
        "**Bahis kararı:** Oranlar sağlanmadığı için "
        "beklenen değer ve bahis kârlılığı hesaplanmadı.",
        "",
        "---",
        "",
    ])

    return "\n".join(lines)


def build_report(
    football_results: list[dict],
    basketball_results: list[dict],
) -> str:
    lines = [
        "# QUANTITATIVE RISK ENGINE V7.1",
        "",
        f"Rapor zamanı: {utc_iso()}",
        "",
        "## Sistem bilgileri",
        "",
        f"- Monte Carlo: {MONTE_CARLO_RUNS:,}",
        f"- Stres testi: {STRESS_RUNS:,}",
        f"- Bootstrap: {BOOTSTRAP_RUNS:,}",
        f"- Veri kalite eşiği: {MIN_DATA_QUALITY}/100",
        "- Veri sağlayıcısı: SportScore",
        "- Bağımsız kaynak doğrulaması: Yapılmadı",
        "- Kullanıcı bahis oranları: Sağlanmadı",
        "",
        "## Futbol analizleri",
        "",
    ]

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
        "## Sistem uyarıları",
        "",
        "- İstatistiksel olasılık kesin sonuç değildir.",
        "- Veri kalitesi eşiği altında bahis seçimi yapılmaz.",
        "- Kullanıcı oranı olmadan EV hesaplanmaz.",
        "- AI yorumları Python hesaplamalarının yerine geçmez.",
        "- Bu rapor yatırım veya kazanç garantisi değildir.",
        "",
    ])

    return "\n".join(lines)


# ============================================================
# TAHMİN TAKİBİ VE KALICI HAFIZA
# ============================================================

def save_predictions(results: list[dict]) -> int:
    saved = 0
    now = utc_now()

    for result in results:
        fixture = result["fixture"]

        if result["quality"] < MIN_DATA_QUALITY:
            continue

        if result["monte_carlo"] is None:
            continue

        kickoff = parse_datetime(fixture.get("kickoff"))

        if kickoff is None or kickoff <= now:
            continue

        prediction = {
            "engine_version": ENGINE_VERSION,
            "fixture_id": fixture["id"],
            "sport": fixture["sport"],
            "home": fixture["home_name"],
            "away": fixture["away_name"],
            "competition": fixture["competition"],
            "kickoff": kickoff.isoformat(),
            "recorded_at": now.isoformat(),
            "data_quality": result["quality"],
            "model": result["model"],
            "monte_carlo": result["monte_carlo"],
            "stress_test": result["stress_test"],
            "bootstrap": result["bootstrap"],
            "odds": None,
            "odds_note": (
                "Kullanıcı oran sağlamadı; oran snapshot'ı yok."
            ),
        }

        append_jsonl(
            PREDICTIONS_FILE,
            prediction
        )

        saved += 1

    return saved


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

    memory["engine_version"] = ENGINE_VERSION
    memory["runs"] = int(memory.get("runs", 0)) + 1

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
        log("Telegram bilgileri eksik; mesaj gönderilmedi.")
        return False

    url = (
        "https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    success = True

    for chunk in split_telegram_message(message):
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": chunk,
            "disable_web_page_preview": True,
        }

        try:
            response = HTTP.post(
                url,
                json=payload,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            data = response.json()

            if not data.get("ok", False):
                success = False
                log("Telegram API mesajı kabul etmedi.")

        except requests.RequestException as exc:
            success = False
            log(f"Telegram gönderim hatası: {exc}")

        except (ValueError, TypeError) as exc:
            success = False
            log(f"Telegram yanıtı okunamadı: {exc}")

        time.sleep(0.3)

    return success


# ============================================================
# ANA PROGRAM
# ============================================================

def run_sport(
    client: SportScoreClient,
    sport: str,
) -> list[dict]:
    log(f"{sport.upper()} maçları alınıyor.")

    try:
        matches = client.get_matches(
            sport=sport,
            limit=50
        )

    except Exception as exc:
        log(
            f"{sport} maç listesi alınamadı: {exc}"
        )
        return []

    results: list[dict] = []

    now = utc_now()

    for raw_match in matches:
        if not isinstance(raw_match, dict):
            continue

        kickoff = fixture_kickoff(raw_match)

        # Geçmiş ve zamanı belirsiz maçlar analiz dışı.
        if kickoff is None or kickoff <= now:
            continue

        try:
            result = analyze_match(
                client,
                raw_match,
                sport
            )

            results.append(result)

            log(
                f"{result['fixture']['home_name']} - "
                f"{result['fixture']['away_name']}: "
                f"{result['decision']} "
                f"(kalite {result['quality']}/100)"
            )

        except Exception as exc:
            fixture = prepare_fixture(
                raw_match,
                sport
            )

            log(
                f"Maç analizi atlandı: "
                f"{fixture['home_name']} - "
                f"{fixture['away_name']}: {exc}"
            )

            results.append({
                "fixture": {
                    **fixture,
                    "kickoff": (
                        fixture["kickoff"].isoformat()
                        if fixture["kickoff"] else None
                    ),
                },
                "quality": 0,
                "quality_notes": [
                    "Analiz sırasında hata oluştu."
                ],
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

    return results


def main() -> int:
    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    log(
        f"QUANTITATIVE RISK ENGINE V{ENGINE_VERSION} başlatıldı."
    )

    log(
        f"Monte Carlo={MONTE_CARLO_RUNS:,}, "
        f"Stres={STRESS_RUNS:,}, "
        f"Bootstrap={BOOTSTRAP_RUNS:,}"
    )

    prompt = load_prompt()

    client = SportScoreClient()

    try:
        football_results = run_sport(
            client,
            "football"
        )

        basketball_results = run_sport(
            client,
            "basketball"
        )

    finally:
        client.close()

    all_results = (
        football_results
        + basketball_results
    )

    statistical_report = build_report(
        football_results,
        basketball_results
    )

    # Gemini yalnızca istatistiksel raporu yorumlar.
    gemini_report = call_gemini(
        statistical_report,
        prompt
    )

    # OpenRouter hem Python raporunu hem Gemini yorumunu
    # eleştirir. Gemini yanıtı yoksa da çalışabilir.
    openrouter_report = call_openrouter(
        statistical_report,
        gemini_report,
        prompt
    )

    report_parts = [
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
    ]

    final_report = "\n".join(report_parts)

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
    log(f"Toplam maç kaydı: {len(all_results)}")
    log(f"Tahmin kaydı: {saved_predictions}")
    log(f"Telegram gönderildi: {telegram_sent}")

    log("Analiz süreci tamamlandı.")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())

    except KeyboardInterrupt:
        log("Program kullanıcı tarafından durduruldu.")
        raise SystemExit(130)

    except Exception as exc:
        log(f"Kritik sistem hatası: {exc}")
        raise SystemExit(1)
