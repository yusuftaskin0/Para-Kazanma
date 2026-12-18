
"""
QUANTITATIVE RISK ENGINE V7.1
Gemini + OpenRouter + Python Simulations + Telegram
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import traceback
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import requests


# ============================================================
# 1. CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

PROMPT_PATH = ROOT / "scripts" / "prompt.md"
MEMORY_PATH = ROOT / "memory.json"
REPORTS_DIR = ROOT / "reports"
PREDICTIONS_PATH = ROOT / "predictions.jsonl"

TR_TZ = timezone(timedelta(hours=3))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
).strip()

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openrouter/free"
).strip()

MAX_RETRIES = max(1, int(os.getenv("MAX_RETRIES", "4")))

GEMINI_TIMEOUT = 240
OPENROUTER_TIMEOUT = 240
TELEGRAM_TIMEOUT = 45

ENABLE_GEMINI_SEARCH = os.getenv(
    "ENABLE_GEMINI_SEARCH", "true"
).lower() in {"1", "true", "yes", "on"}

MONTE_CARLO_RUNS = 500_000
STRESS_TEST_RUNS = 250_000
BOOTSTRAP_RUNS = 50_000

RETRYABLE_STATUS_CODES = {
    408, 409, 425, 429, 500, 502, 503, 504
}

RETRY_DELAYS = [5, 15, 30, 45]

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "QuantitativeRiskEngine/7.1"
})


# ============================================================
# 2. GENERAL HELPERS
# ============================================================

def log(message: str) -> None:
    now = datetime.now(TR_TZ).strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now} TSI] {message}", flush=True)


def safe_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    return str(value)


def load_prompt() -> str:

    if not PROMPT_PATH.exists():
        raise FileNotFoundError(
            f"Prompt bulunamadi: {PROMPT_PATH}"
        )

    prompt = PROMPT_PATH.read_text(
        encoding="utf-8"
    ).strip()

    if len(prompt) < 500:
        raise ValueError("prompt.md bos veya cok kisa.")

    if "QUANTITATIVE RISK ENGINE V7.1" not in prompt:
        raise ValueError("V7.1 prompt basligi bulunamadi.")

    return prompt


def load_memory() -> dict:

    default = {
        "test_start_date": None,
        "test_day": 0,
        "total_runs": 0,
        "successful_runs": 0,
        "failed_runs": 0,
        "total_predictions": 0,
        "wins": 0,
        "losses": 0,
        "void": 0,
        "last_run": None,
        "last_status": None
    }

    if not MEMORY_PATH.exists():
        return default

    try:
        loaded = json.loads(
            MEMORY_PATH.read_text(encoding="utf-8")
        )

        if not isinstance(loaded, dict):
            raise ValueError("memory.json formati gecersiz.")

        default.update(loaded)
        return default

    except Exception as exc:

        backup = MEMORY_PATH.with_suffix(
            f".corrupt-{datetime.now(TR_TZ).strftime('%Y%m%d-%H%M%S')}.json"
        )

        try:
            MEMORY_PATH.replace(backup)
            log(f"UYARI: Bozuk hafiza yedeklendi: {backup.name}")
        except Exception:
            log(f"UYARI: Hafiza okunamadi: {exc}")

        return default


def save_memory(memory: dict) -> None:

    MEMORY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_path = MEMORY_PATH.with_suffix(".json.tmp")

    temp_path.write_text(
        json.dumps(
            memory,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    temp_path.replace(MEMORY_PATH)


def get_retry_delay(response, attempt: int) -> int:

    if response is not None:

        retry_after = response.headers.get("Retry-After")

        if retry_after:

            try:
                return min(120, max(1, int(float(retry_after))))
            except ValueError:
                pass

    return RETRY_DELAYS[
        min(attempt, len(RETRY_DELAYS) - 1)
    ]


# ============================================================
# 3. API REQUEST WITH RETRIES
# ============================================================

def post_with_retries(
    url: str,
    headers: dict,
    payload: dict,
    timeout: int,
    service_name: str
):

    last_error = None
    response = None

    for attempt in range(MAX_RETRIES):

        try:

            response = SESSION.post(
                url,
                headers=headers,
                json=payload,
                timeout=timeout
            )

            if response.status_code == 200:
                return response

            log(
                f"{service_name} HTTP {response.status_code}: "
                f"{response.text[:1000]}"
            )

            if response.status_code not in RETRYABLE_STATUS_CODES:
                response.raise_for_status()

            if attempt < MAX_RETRIES - 1:

                delay = get_retry_delay(response, attempt)

                log(
                    f"{service_name}: {delay} saniye sonra tekrar."
                )

                time.sleep(delay)

        except requests.RequestException as exc:

            last_error = exc

            if (
                response is not None
                and response.status_code not in RETRYABLE_STATUS_CODES
            ):
                raise

            if attempt < MAX_RETRIES - 1:

                delay = get_retry_delay(response, attempt)

                log(
                    f"{service_name} baglanti hatasi: {exc}"
                )

                time.sleep(delay)

    if last_error:
        raise RuntimeError(
            f"{service_name} basarisiz: {last_error}"
        )

    if response is not None:
        raise RuntimeError(
            f"{service_name} {MAX_RETRIES} denemede basarisiz. "
            f"Son HTTP kodu: {response.status_code}"
        )

    raise RuntimeError(f"{service_name} istegi tamamlanamadi.")


# ============================================================
# 4. GEMINI ANALYSIS
# ============================================================

MACHINE_OUTPUT_INSTRUCTIONS = """
RAPORUN SONUNA MACHINE_DATA_JSON adinda bir JSON kod blogu ekle.

JSON semasi:

{
  "fixtures": [
    {
      "sport": "football",
      "competition": "",
      "date_time_tr": "",
      "home_or_player_1": "",
      "away_or_player_2": "",
      "fixture_status": "scheduled",
      "data_quality_score": null,
      "data_quality_reasons": [],
      "source_urls": [],
      "home_expected_goals": null,
      "away_expected_goals": null,
      "home_expected_points": null,
      "away_expected_points": null,
      "home_points_sd": null,
      "away_points_sd": null,
      "historical_goal_differences": [],
      "historical_margin": [],
      "misli_odds": {},
      "model_probabilities": {},
      "recommended_market": null,
      "recommended_selection": null,
      "recommendation_status": "NO_BET",
      "notes": ""
    }
  ]
}

ZORUNLU KURALLAR:

- En fazla 6 mac.
- Bilinmeyen sayisal degerleri null birak.
- Veri uydurma.
- Kaynak URL uydurma.
- Misli orani kullanici tarafindan verilmedigi icin odds bos olsun.
- Futbol icin beklenen gol degerlerini yalnizca destekleniyorsa yaz.
- Basketbol icin beklenen sayi ve standart sapma degerlerini
  yalnizca destekleniyorsa yaz.
- Gecmis mac verilerini uydurma.
- Veri kalitesi 80 altindaysa NO_BET kullan.
- Fikstur dogrulanamiyorsa NO_BET kullan.
- Baslamis maclara bahis onerme.
- Olasiliklar 0 ile 1 arasinda olsun.
- Tenis ve voleybolda uygun model yoksa NO_BET kullan.
"""


def extract_gemini_text(data: dict) -> str:

    candidates = data.get("candidates") or []

    if not candidates:
        raise ValueError("Gemini candidates bulunamadi.")

    parts = (
        candidates[0].get("content") or {}
    ).get("parts") or []

    texts = [
        safe_text(part.get("text"))
        for part in parts
        if part.get("text")
    ]

    result = "\n".join(texts).strip()

    if not result:
        raise ValueError("Gemini bos yanit dondurdu.")

    return result


def extract_grounding_sources(data: dict) -> list:

    sources = {}

    for candidate in data.get("candidates") or []:

        metadata = candidate.get("groundingMetadata") or {}

        for chunk in metadata.get("groundingChunks") or []:

            web_data = chunk.get("web") or {}

            uri = safe_text(web_data.get("uri"))
            title = safe_text(web_data.get("title")) or uri

            if uri.startswith("http"):
                sources[uri] = {
                    "title": title,
                    "url": uri
                }

    return list(sources.values())


def call_gemini(prompt: str):

    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY eksik.")

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent"
    )

    headers = {
        "x-goog-api-key": GEMINI_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": (
                            prompt
                            + "\n\n"
                            + MACHINE_OUTPUT_INSTRUCTIONS
                        )
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 16000
        }
    }

    if ENABLE_GEMINI_SEARCH:
        payload["tools"] = [
            {"google_search": {}}
        ]

    log(f"GEMINI: Baslatiliyor. Model={GEMINI_MODEL}")

    response = post_with_retries(
        url=url,
        headers=headers,
        payload=payload,
        timeout=GEMINI_TIMEOUT,
        service_name="GEMINI"
    )

    data = response.json()

    report = extract_gemini_text(data)
    sources = extract_grounding_sources(data)

    log(
        f"GEMINI BASARILI. "
        f"Rapor={len(report)} karakter, kaynak={len(sources)}"
    )

    return report, sources


# ============================================================
# 5. OPENROUTER SECOND ANALYSIS
# ============================================================

def extract_openrouter_text(data: dict) -> str:

    choices = data.get("choices") or []

    if not choices:
        raise ValueError("OpenRouter choices bulunamadi.")

    message = choices[0].get("message") or {}
    content = message.get("content")

    if isinstance(content, str):
        result = content.strip()

    elif isinstance(content, list):

        result = "\n".join(
            safe_text(item.get("text"))
            for item in content
            if isinstance(item, dict) and item.get("text")
        ).strip()

    else:
        result = ""

    if not result:
        raise ValueError("OpenRouter bos yanit dondurdu.")

    return result


def call_openrouter(
    prompt: str,
    gemini_report: str | None
) -> str:

    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY eksik.")

    if gemini_report:

        task = f"""
Sen ikinci ve elestirel analiz motorusun.

Gemini raporunu incele.

1. Veri hatalarini bul.
2. Fikstur ve tarih iddialarini sorgula.
3. Olasiliklari ve model varsayimlarini incele.
4. Veri kalitesi puanlarini denetle.
5. Favori ve surpriz risklerini degerlendir.
6. Eksik bilgileri acikla.
7. Misli orani olmadigi icin EV uydurma.
8. Yeni kaynak aramadiysan kaynak aradigini iddia etme.
9. Gemini ile ayni fikirde olmadigin noktalar varsa acikla.
10. Guvenilir olmayan secimlerde BAHIS YOK de.

GEMINI RAPORU:

{gemini_report}
"""

    else:

        task = """
Gemini calismadi.

Birinci motorun raporu bulunmuyor.
Guncel fikstur ve sakatlik bilgilerini dogruladigini iddia etme.
Guncel bilgi gerektiren konularda BAHIS YOK de.
"""

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/yusuftaskin0/Para-Kazanma",
        "X-Title": "Quantitative Risk Engine V7.1"
    }

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Bagimsiz spor istatistik ve risk analistisin. "
                    "Veri, oran, kaynak veya simulasyon uydurma."
                )
            },
            {
                "role": "user",
                "content": prompt + "\n\n" + task
            }
        ],
        "temperature": 0.2,
        "max_tokens": 12000
    }

    log(f"OPENROUTER: Baslatiliyor. Model={OPENROUTER_MODEL}")

    response = post_with_retries(
        url=url,
        headers=headers,
        payload=payload,
        timeout=OPENROUTER_TIMEOUT,
        service_name="OPENROUTER"
    )

    result = extract_openrouter_text(response.json())

    log(
        f"OPENROUTER BASARILI. "
        f"Rapor={len(result)} karakter"
    )

    return result


# ============================================================
# 6. MACHINE DATA EXTRACTION
# ============================================================

def extract_machine_json(report: str):

    patterns = [
        r"MACHINE_DATA_JSON\s*```json\s*(.*?)```",
        r"```json\s*(\{.*?\"fixtures\".*?\})\s*```"
    ]

    for pattern in patterns:

        matches = re.findall(
            pattern,
            report,
            flags=re.IGNORECASE | re.DOTALL
        )

        for candidate in reversed(matches):

            try:

                parsed = json.loads(candidate.strip())

                if (
                    isinstance(parsed, dict)
                    and isinstance(parsed.get("fixtures"), list)
                ):
                    return parsed

            except json.JSONDecodeError:
                continue

    return None


def number_or_none(value, minimum=0.0):

    if isinstance(value, bool):
        return None

    if not isinstance(value, (int, float)):
        return None

    value = float(value)

    if not np.isfinite(value) or value < minimum:
        return None

    return value


def validate_fixtures(machine_data):

    if not machine_data:
        return []

    fixtures = machine_data.get("fixtures")

    if not isinstance(fixtures, list):
        return []

    valid = []

    for fixture in fixtures[:6]:

        if not isinstance(fixture, dict):
            continue

        sport = safe_text(
            fixture.get("sport")
        ).lower()

        if sport not in {
            "football",
            "basketball",
            "tennis",
            "volleyball"
        }:
            continue

        fixture["sport"] = sport

        numeric_fields = [
            "home_expected_goals",
            "away_expected_goals",
            "home_expected_points",
            "away_expected_points"
        ]

        for field in numeric_fields:
            fixture[field] = number_or_none(
                fixture.get(field)
            )

        fixture["home_points_sd"] = number_or_none(
            fixture.get("home_points_sd"),
            minimum=0.01
        )

        fixture["away_points_sd"] = number_or_none(
            fixture.get("away_points_sd"),
            minimum=0.01
        )

        valid.append(fixture)

    return valid


# ============================================================
# 7. BOOTSTRAP
# ============================================================

def bootstrap_mean_interval(values):

    if not isinstance(values, list) or len(values) < 5:

        return (
            "CALISTIRILMADI: En az 5 kaynaklandirilmis "
            "gecmis gozlem bulunmuyor."
        )

    try:
        sample = np.asarray(values, dtype=float)

    except (TypeError, ValueError):

        return "CALISTIRILMADI: Gozlemler sayisal degil."

    sample = sample[np.isfinite(sample)]

    if len(sample) < 5:

        return "CALISTIRILMADI: Gecerli gozlem sayisi yetersiz."

    rng = np.random.default_rng()

    bootstrap_means = np.empty(
        BOOTSTRAP_RUNS,
        dtype=float
    )

    chunk_size = max(
        1,
        min(500, 2_000_000 // len(sample))
    )

    start = 0

    while start < BOOTSTRAP_RUNS:

        count = min(
            chunk_size,
            BOOTSTRAP_RUNS - start
        )

        indices = rng.integers(
            0,
            len(sample),
            size=(count, len(sample))
        )

        bootstrap_means[start:start + count] = (
            sample[indices].mean(axis=1)
        )

        start += count

    low, high = np.percentile(
        bootstrap_means,
        [2.5, 97.5]
    )

    return (
        f"CALISTIRILDI: {BOOTSTRAP_RUNS:,} tekrar. "
        f"Ortalama={sample.mean():.3f}; "
        f"%95 aralik=[{low:.3f}, {high:.3f}]"
    )


# ============================================================
# 8. FOOTBALL MONTE CARLO AND STRESS TEST
# ============================================================

def simulate_football(fixture):

    home_lambda = fixture.get(
        "home_expected_goals"
    )

    away_lambda = fixture.get(
        "away_expected_goals"
    )

    if home_lambda is None or away_lambda is None:

        return (
            "MONTE CARLO CALISTIRILMADI: "
            "Beklenen gol parametreleri eksik."
        )

    if home_lambda > 8 or away_lambda > 8:

        return (
            "MONTE CARLO CALISTIRILMADI: "
            "Parametreler makul sinirin disinda."
        )

    rng = np.random.default_rng()

    home_goals = rng.poisson(
        home_lambda,
        MONTE_CARLO_RUNS
    )

    away_goals = rng.poisson(
        away_lambda,
        MONTE_CARLO_RUNS
    )

    home_win = np.mean(
        home_goals > away_goals
    )

    draw = np.mean(
        home_goals == away_goals
    )

    away_win = np.mean(
        home_goals < away_goals
    )

    over_25 = np.mean(
        (home_goals + away_goals) >= 3
    )

    btts = np.mean(
        (home_goals > 0)
        & (away_goals > 0)
    )

    stress_home_lambda = (
        home_lambda
        * rng.uniform(0.85, 1.15, STRESS_TEST_RUNS)
    )

    stress_away_lambda = (
        away_lambda
        * rng.uniform(0.85, 1.15, STRESS_TEST_RUNS)
    )

    stress_home = rng.poisson(
        stress_home_lambda
    )

    stress_away = rng.poisson(
        stress_away_lambda
    )

    stress_home_win = np.mean(
        stress_home > stress_away
    )

    stress_draw = np.mean(
        stress_home == stress_away
    )

    stress_away_win = np.mean(
        stress_home < stress_away
    )

    bootstrap = bootstrap_mean_interval(
        fixture.get(
            "historical_goal_differences",
            []
        )
    )

    return f"""
MODEL: Bagimsiz Poisson gol modeli.
Ev lambda: {home_lambda:.3f}
Deplasman lambda: {away_lambda:.3f}

MONTE CARLO: GERCEKTEN CALISTIRILDI.
Tekrar: {MONTE_CARLO_RUNS:,}

Ev galibiyeti: {home_win:.2%}
Beraberlik: {draw:.2%}
Deplasman galibiyeti: {away_win:.2%}
2.5 ust: {over_25:.2%}
Karsilikli gol: {btts:.2%}

STRES TESTI: GERCEKTEN CALISTIRILDI.
Tekrar: {STRESS_TEST_RUNS:,}

Ev galibiyeti: {stress_home_win:.2%}
Beraberlik: {stress_draw:.2%}
Deplasman galibiyeti: {stress_away_win:.2%}

BOOTSTRAP:
{bootstrap}

SINIRLAMA:
Bagimsiz Poisson varsayimi kullanildi.
Bu hesaplama Dixon-Coles duzeltmesi degildir.
"""


# ============================================================
# 9. BASKETBALL MONTE CARLO AND STRESS TEST
# ============================================================

def simulate_basketball(fixture):

    home_mean = fixture.get(
        "home_expected_points"
    )

    away_mean = fixture.get(
        "away_expected_points"
    )

    home_sd = fixture.get(
        "home_points_sd"
    )

    away_sd = fixture.get(
        "away_points_sd"
    )

    if None in (
        home_mean,
        away_mean,
        home_sd,
        away_sd
    ):

        return (
            "MONTE CARLO CALISTIRILMADI: "
            "Beklenen sayi veya standart sapma eksik."
        )

    if (
        home_sd > 60
        or away_sd > 60
        or home_mean > 200
        or away_mean > 200
    ):

        return (
            "MONTE CARLO CALISTIRILMADI: "
            "Parametreler makul sinirin disinda."
        )

    rng = np.random.default_rng()

    home_scores = rng.normal(
        home_mean,
        home_sd,
        MONTE_CARLO_RUNS
    )

    away_scores = rng.normal(
        away_mean,
        away_sd,
        MONTE_CARLO_RUNS
    )

    margin = home_scores - away_scores

    total = home_scores + away_scores

    home_win = np.mean(
        margin > 0
    )

    close_result = np.mean(
        np.abs(margin) < 0.5
    )

    stress_home_mean = (
        home_mean
        * rng.uniform(0.95, 1.05, STRESS_TEST_RUNS)
    )

    stress_away_mean = (
        away_mean
        * rng.uniform(0.95, 1.05, STRESS_TEST_RUNS)
    )

    stress_home = rng.normal(
        stress_home_mean,
        home_sd
    )

    stress_away = rng.normal(
        stress_away_mean,
        away_sd
    )

    stress_home_win = np.mean(
        stress_home > stress_away
    )

    bootstrap = bootstrap_mean_interval(
        fixture.get("historical_margin", [])
    )

    return f"""
MODEL: Bagimsiz Normal sayi dagilimi.

Ev beklenen sayi: {home_mean:.2f}
Ev standart sapma: {home_sd:.2f}

Deplasman beklenen sayi: {away_mean:.2f}
Deplasman standart sapma: {away_sd:.2f}

MONTE CARLO: GERCEKTEN CALISTIRILDI.
Tekrar: {MONTE_CARLO_RUNS:,}

Ev galibiyeti: {home_win:.2%}
Beraberlige yakin sonuc: {close_result:.2%}
Ortalama toplam sayi: {total.mean():.2f}
Ortalama sayi farki: {margin.mean():.2f}

STRES TESTI: GERCEKTEN CALISTIRILDI.
Tekrar: {STRESS_TEST_RUNS:,}
Ev galibiyeti: {stress_home_win:.2%}

BOOTSTRAP:
{bootstrap}

SINIRLAMA:
Normal dagilim yaklasik modeldir.
"""


# ============================================================
# 10. RUN SIMULATIONS
# ============================================================

def run_simulations(fixtures):

    sections = [
        "## PYTHON ISTATISTIKSEL HESAPLAMA DENETIMI"
    ]

    if not fixtures:

        return (
            "## PYTHON ISTATISTIKSEL HESAPLAMA DENETIMI\n\n"
            "CALISTIRILMADI: Makine verisi ayrisamadi.\n"
        )

    for index, fixture in enumerate(
        fixtures,
        start=1
    ):

        home = safe_text(
            fixture.get("home_or_player_1")
        ) or "Bilinmeyen taraf 1"

        away = safe_text(
            fixture.get("away_or_player_2")
        ) or "Bilinmeyen taraf 2"

        title = (
            f"### {index}. {home} - {away} "
            f"({fixture['sport']})"
        )

        if fixture["sport"] == "football":

            result = simulate_football(fixture)

        elif fixture["sport"] == "basketball":

            result = simulate_basketball(fixture)

        else:

            result = (
                "MONTE CARLO / STRES / BOOTSTRAP "
                "CALISTIRILMADI. Bu surumde tenis ve "
                "voleybol icin sayisal simulasyon modeli yok."
            )

        sections.append(
            title + "\n\n" + result
        )

    return "\n\n".join(sections)


# ============================================================
# 11. PREDICTION HISTORY
# ============================================================

def append_predictions(fixtures, run_id):

    if not fixtures:
        return 0

    PREDICTIONS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    count = 0

    with PREDICTIONS_PATH.open(
        "a",
        encoding="utf-8"
    ) as file:

        for fixture in fixtures:

            record = {
                "run_id": run_id,
                "recorded_at": datetime.now(
                    TR_TZ
                ).isoformat(),
                "model_version": "V7.1",
                "sport": fixture.get("sport"),
                "competition": fixture.get("competition"),
                "date_time_tr": fixture.get("date_time_tr"),
                "home_or_player_1": fixture.get(
                    "home_or_player_1"
                ),
                "away_or_player_2": fixture.get(
                    "away_or_player_2"
                ),
                "fixture_status": fixture.get(
                    "fixture_status"
                ),
                "data_quality_score": fixture.get(
                    "data_quality_score"
                ),
                "misli_odds": fixture.get(
                    "misli_odds"
                ) or {},
                "model_probabilities": fixture.get(
                    "model_probabilities"
                ) or {},
                "recommendation_status": fixture.get(
                    "recommendation_status"
                ),
                "recommended_market": fixture.get(
                    "recommended_market"
                ),
                "recommended_selection": fixture.get(
                    "recommended_selection"
                ),
                "source_urls": fixture.get(
                    "source_urls"
                ) or []
            }

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )

            count += 1

    return count


# ============================================================
# 12. TELEGRAM
# ============================================================

def split_telegram_message(
    text: str,
    limit: int = 3800
):

    chunks = []
    remaining = text.strip()

    while len(remaining) > limit:

        split_at = remaining.rfind(
            "\n",
            0,
            limit
        )

        if split_at < limit // 2:
            split_at = limit

        chunks.append(
            remaining[:split_at].strip()
        )

        remaining = remaining[split_at:].strip()

    if remaining:
        chunks.append(remaining)

    return chunks or ["Bos rapor."]


def send_telegram(report: str) -> bool:

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:

        log("TELEGRAM: Token veya Chat ID eksik.")
        return False

    url = (
        f"https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    chunks = split_telegram_message(report)

    for index, chunk in enumerate(
        chunks,
        start=1
    ):

        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": chunk,
            "disable_web_page_preview": True
        }

        sent = False

        for attempt in range(MAX_RETRIES):

            try:

                response = SESSION.post(
                    url,
                    json=payload,
                    timeout=TELEGRAM_TIMEOUT
                )

                if response.status_code == 200:

                    body = response.json()

                    if body.get("ok") is True:

                        log(
                            f"TELEGRAM: Mesaj gonderildi "
                            f"{index}/{len(chunks)}"
                        )

                        sent = True
                        break

                log(
                    f"TELEGRAM HATA: "
                    f"{response.status_code} "
                    f"{response.text[:500]}"
                )

                if (
                    response.status_code
                    not in RETRYABLE_STATUS_CODES
                ):
                    break

                if attempt < MAX_RETRIES - 1:

                    time.sleep(
                        get_retry_delay(
                            response,
                            attempt
                        )
                    )

            except requests.RequestException as exc:

                log(f"TELEGRAM BAGLANTI HATASI: {exc}")

                if attempt < MAX_RETRIES - 1:

                    time.sleep(
                        RETRY_DELAYS[
                            min(
                                attempt,
                                len(RETRY_DELAYS) - 1
                            )
                        ]
                    )

        if not sent:

            log(
                f"TELEGRAM: {index}. parca gonderilemedi. "
                "Baglanti hatasinda kopya mesaj riski vardir."
            )

            return False

    log("TELEGRAM: Tum mesajlar gonderildi.")

    return True


# ============================================================
# 13. REPORT BUILDER
# ============================================================

def build_report(
    now,
    run_id,
    memory,
    prompt_chars,
    gemini_report,
    gemini_error,
    sources,
    second_report,
    second_error,
    simulation_report,
    fixture_count
):

    lines = [

        "# QUANTITATIVE RISK ENGINE V7.1",

        f"Tarih: {now.strftime('%Y-%m-%d %H:%M')} TSI",

        f"Run ID: {run_id}",

        f"Test gunu: {memory.get('test_day', 0)}",

        f"Gemini modeli: {GEMINI_MODEL}",

        f"OpenRouter modeli: {OPENROUTER_MODEL}",

        f"Prompt karakteri: {prompt_chars}",

        f"Ayrisan fikstur: {fixture_count}",

        "",

        "## 1. API DURUMU",

        f"Gemini: {'BASARILI' if gemini_report else 'BASARISIZ'}",

        f"Gemini hata: {gemini_error or 'Yok'}",

        f"OpenRouter: {'BASARILI' if second_report else 'BASARISIZ'}",

        f"OpenRouter hata: {second_error or 'Yok'}",

        "",

        "## 2. GEMINI ANALIZI",

        gemini_report or "Gemini raporu alinamadi.",

        "",

        "## 3. OPENROUTER ANALIZI",

        second_report or "OpenRouter raporu alinamadi.",

        "",

        simulation_report,

        "",

        "## 4. KAYNAKLAR"
    ]

    if sources:

        for source in sources:

            lines.append(
                f"- [{source['title']}]({source['url']})"
            )

    else:

        lines.append(
            "Gemini yanitindan grounding kaynak baglantisi alinamadi."
        )

    lines.extend([

        "",

        "## 5. SINIRLAMALAR",

        "- Misli orani verilmediginde EV hesaplanmaz.",

        "- AI tarafindan uretilen parametreler kaynaklandirilmalidir.",

        "- Simulasyon girdilerinin dogrulugu ayrica denetlenmelidir.",

        "- Sonuc verisi entegrasyonu olmadigindan ROI ve Brier Score "
        "hesaplanmis sayilmaz.",

        "- Tahminler predictions.jsonl dosyasina kaydedilir.",

        "",

        "## 6. SISTEM HAFIZASI",

        f"Toplam calistirma: {memory.get('total_runs', 0)}",

        f"Basarili calistirma: {memory.get('successful_runs', 0)}",

        f"Basarisiz calistirma: {memory.get('failed_runs', 0)}",

        f"Toplam tahmin kaydi: {memory.get('total_predictions', 0)}",

        ""
    ])

    return "\n".join(lines)


# ============================================================
# 14. MAIN
# ============================================================

def main() -> int:

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    now = datetime.now(TR_TZ)

    run_id = now.strftime(
        "%Y%m%d-%H%M%S"
    )

    report_path = REPORTS_DIR / (
        f"{now.strftime('%Y-%m-%d')}_{run_id}.md"
    )

    memory = load_memory()

    memory["test_day"] = int(
        memory.get("test_day", 0)
    ) + 1

    memory["total_runs"] = int(
        memory.get("total_runs", 0)
    ) + 1

    memory["last_run"] = now.strftime(
        "%Y-%m-%d %H:%M TSI"
    )

    if not memory.get("test_start_date"):
        memory["test_start_date"] = now.strftime(
            "%Y-%m-%d"
        )

    gemini_report = None
    gemini_error = None

    second_report = None
    second_error = None

    sources = []
    fixtures = []

    prompt_chars = 0

    simulation_report = (
        "## PYTHON ISTATISTIKSEL HESAPLAMA DENETIMI\n\n"
        "CALISTIRILMADI: Analiz verisi alinmadi."
    )

    # Load prompt
    try:

        prompt = load_prompt()

        prompt_chars = len(prompt)

        log(
            f"PROMPT V7.1 YUKLENDI: "
            f"{prompt_chars:,} karakter"
        )

    except Exception as exc:

        prompt = ""

        gemini_error = str(exc)

        log(f"PROMPT HATASI: {exc}")

    # Gemini
    if prompt:

        try:

            gemini_report, sources = call_gemini(
                prompt
            )

            machine_data = extract_machine_json(
                gemini_report
            )

            fixtures = validate_fixtures(
                machine_data
            )

            simulation_report = run_simulations(
                fixtures
            )

            log(
                f"PYTHON: {len(fixtures)} fikstur kontrol edildi."
            )

        except Exception as exc:

            gemini_error = (
                f"{type(exc).__name__}: {exc}"
            )

            log(f"GEMINI HATA: {gemini_error}")

            log(traceback.format_exc()[-2500:])

        # OpenRouter
        try:

            second_report = call_openrouter(
                prompt,
                gemini_report
            )

        except Exception as exc:

            second_error = (
                f"{type(exc).__name__}: {exc}"
            )

            log(f"OPENROUTER HATA: {second_error}")

            log(traceback.format_exc()[-2500:])

    prediction_count = append_predictions(
        fixtures,
        run_id
    )

    memory["total_predictions"] = int(
        memory.get("total_predictions", 0)
    ) + prediction_count

    analysis_success = bool(
        gemini_report and second_report
    )

    if analysis_success:

        memory["successful_runs"] = int(
            memory.get("successful_runs", 0)
        ) + 1

        memory["last_status"] = "FULL_SUCCESS"

    else:

        memory["failed_runs"] = int(
            memory.get("failed_runs", 0)
        ) + 1

        memory["last_status"] = "PARTIAL_OR_FAILED"

    report = build_report(
        now=now,
        run_id=run_id,
        memory=memory,
        prompt_chars=prompt_chars,
        gemini_report=gemini_report,
        gemini_error=gemini_error,
        sources=sources,
        second_report=second_report,
        second_error=second_error,
        simulation_report=simulation_report,
        fixture_count=len(fixtures)
    )

    # Save report before Telegram.
    report_path.write_text(
        report,
        encoding="utf-8"
    )

    log(
        f"RAPOR KAYDEDILDI: "
        f"{report_path.relative_to(ROOT)}"
    )

    telegram_success = send_telegram(
        report
    )

    memory["last_telegram_status"] = (
        "SUCCESS" if telegram_success else "FAILED"
    )

    save_memory(memory)

    log("MEMORY KAYDEDILDI.")

    if not analysis_success:

        log(
            "ANALIZ TAMAMLANAMADI: "
            "En az bir AI motoru basarisiz."
        )

        return 1

    if not telegram_success:

        log(
            "ANALIZ BASARILI; "
            "TELEGRAM TESLIMATI BASARISIZ."
        )

        return 1

    log(
        "TAM BASARI: Iki AI motoru ve Telegram tamamlandi."
    )

    return 0


if __name__ == "__main__":

    try:

        sys.exit(main())

    except KeyboardInterrupt:

        log("Calisma durduruldu.")
        sys.exit(130)

    except Exception as exc:

        log(
            f"KRITIK HATA: {type(exc).__name__}: {exc}"
        )

        log(traceback.format_exc()[-4000:])

        sys.exit(1)
