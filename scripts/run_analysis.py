
#!/usr/bin/env python3
"""QUANTITATIVE RISK ENGINE V7.1"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import hashlib
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from typing import Any

import requests
import numpy as np


# ============================================================
# 1. DOSYA VE API AYARLARI
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

PROMPT_FILE = ROOT / "scripts" / "prompt.md"
MEMORY_FILE = ROOT / "memory.json"
PREDICTIONS_FILE = ROOT / "predictions.jsonl"
REPORTS_DIR = ROOT / "reports"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
).strip()

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openrouter/free"
).strip()

HTTP_TIMEOUT = int(os.getenv("HTTP_TIMEOUT", "90"))

MAX_TELEGRAM_CHARS = 3500

MONTE_CARLO_N = 500_000
STRESS_TEST_N = 250_000
BOOTSTRAP_N = 50_000

SESSION = requests.Session()

SESSION.headers.update({
    "User-Agent": "QuantitativeRiskEngine/7.1"
})


# ============================================================
# 2. ZAMAN VE DOSYA İŞLEMLERİ
# ============================================================

def now_local_label() -> str:
    return datetime.now(
        ZoneInfo("Europe/Istanbul")
    ).strftime("%Y-%m-%d %H:%M:%S %Z")


def atomic_write_json(
    path: Path,
    payload: dict[str, Any]
) -> None:

    path.parent.mkdir(parents=True, exist_ok=True)

    tmp = path.with_suffix(path.suffix + ".tmp")

    tmp.write_text(
        json.dumps(
            payload,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    tmp.replace(path)


def load_memory() -> dict[str, Any]:

    if not MEMORY_FILE.exists():
        return {
            "test_day": 0,
            "runs": []
        }

    try:

        data = json.loads(
            MEMORY_FILE.read_text(encoding="utf-8")
        )

        if isinstance(data, dict):
            return data

        return {
            "test_day": 0,
            "runs": []
        }

    except (json.JSONDecodeError, OSError):

        backup = MEMORY_FILE.with_name(
            f"memory.corrupt.{int(time.time())}.json"
        )

        try:
            MEMORY_FILE.replace(backup)
        except OSError:
            pass

        return {
            "test_day": 0,
            "runs": [],
            "memory_recovery_warning":
                "Önceki memory.json okunamadı."
        }


def load_prompt() -> str:

    if not PROMPT_FILE.exists():
        raise FileNotFoundError(
            f"Prompt dosyası bulunamadı: {PROMPT_FILE}"
        )

    prompt = PROMPT_FILE.read_text(
        encoding="utf-8"
    ).strip()

    if not prompt:
        raise ValueError("scripts/prompt.md boş.")

    return prompt


# ============================================================
# 3. MAKİNE VERİSİ ŞEMASI
# ============================================================

MACHINE_INSTRUCTIONS = r"""

--- OTOMATİK RAPORLAMA İÇİN MAKİNE VERİSİ ---

Raporunun en sonuna MACHINE_DATA_JSON başlığı altında
tek bir JSON kod bloğu ekle.

Yalnızca gerçekten dayanağı olan sayısal değerleri doldur.

Bilinmeyen değerleri null bırak.

Uydurma veri, oran, sakatlık, kadro, xG veya geçmiş maç
sonucu üretme.

Şema:

{
  "matches": [
    {
      "match_id": "benzersiz-id",
      "sport": "football veya basketball",
      "home": "Ev sahibi",
      "away": "Deplasman",
      "data_quality": 0,
      "data_notes": "Kaynak ve eksik veri notu",

      "home_lambda": null,
      "away_lambda": null,

      "home_mean": null,
      "away_mean": null,
      "margin_sd": null,

      "historical_values": [],

      "market_odds": {},
      "model_probabilities": {},

      "recommendation": "BAHİS YOK"
    }
  ]
}

FUTBOL:
home_lambda ve away_lambda gol beklentileridir.

BASKETBOL:
home_mean ve away_mean sayı beklentileridir.
margin_sd sayı farkının standart sapmasıdır.

historical_values yalnızca gerçek geçmiş gözlemlerinden
oluşmalıdır.

En az 5 gerçek gözlem yoksa boş liste bırak.

Market odds ve model probabilities yalnızca gerçekten
biliniyorsa sayısal değer içersin.

Bilinmeyen değerleri uydurma.
"""


# ============================================================
# 4. HTTP HATA YÖNETİMİ
# ============================================================

def parse_retry_delay(
    response: requests.Response
) -> float | None:

    value = response.headers.get("Retry-After")

    if value:

        try:
            return max(
                0.0,
                min(float(value), 30.0)
            )

        except ValueError:
            pass

    try:

        body = response.json()

        message = json.dumps(
            body,
            ensure_ascii=False
        )

        match = re.search(
            r"retryDelay\s*[:=]\s*[\"']?(\d+(?:\.\d+)?)s",
            message,
            re.I
        )

        if match:
            return max(
                0.0,
                min(float(match.group(1)), 30.0)
            )

    except (ValueError, requests.JSONDecodeError):
        pass

    return None


def response_error(
    response: requests.Response
) -> str:

    try:

        body = response.json()

        error = body.get("error", body)

        if isinstance(error, dict):

            message = (
                error.get("message")
                or error.get("status")
                or str(error)
            )

            status = error.get("status")

            details = error.get("details")

            extra = ""

            if status:
                extra += f" | status={status}"

            if details:
                extra += (
                    " | details="
                    + json.dumps(
                        details,
                        ensure_ascii=False
                    )[:1200]
                )

            return (
                f"HTTP {response.status_code}: "
                f"{message}{extra}"
            )

        return (
            f"HTTP {response.status_code}: "
            f"{str(error)[:1500]}"
        )

    except (ValueError, requests.JSONDecodeError):

        return (
            f"HTTP {response.status_code}: "
            f"{response.text[:1500]}"
        )


def post_with_transient_retries(
    url: str,
    *,
    headers: dict[str, str],
    payload: dict[str, Any],
    engine: str
) -> requests.Response:

    # 429 hatasında tekrar ederek kotayı tüketmiyoruz.

    for attempt in range(1, 3):

        try:

            response = SESSION.post(
                url,
                headers=headers,
                json=payload,
                timeout=HTTP_TIMEOUT
            )

        except requests.RequestException as exc:

            if attempt == 2:

                raise RuntimeError(
                    f"{engine}: bağlantı hatası: {exc}"
                ) from exc

            time.sleep(2 * attempt)
            continue

        if response.status_code == 429:

            delay = parse_retry_delay(response)

            suffix = (
                f"; önerilen bekleme={delay:.1f}s"
                if delay is not None
                else ""
            )

            raise RuntimeError(
                f"{engine}: {response_error(response)}"
                f"{suffix}. Kota hatasında tekrar denenmedi."
            )

        if response.status_code in (
            500, 502, 503, 504
        ) and attempt == 1:

            time.sleep(2)
            continue

        if not response.ok:

            raise RuntimeError(
                f"{engine}: {response_error(response)}"
            )

        return response

    raise RuntimeError(
        f"{engine}: istek tamamlanamadı."
    )


# ============================================================
# 5. GEMINI API
# ============================================================

def call_gemini(prompt: str) -> str:

    if not GEMINI_API_KEY:

        raise RuntimeError(
            "GEMINI_API_KEY GitHub Secret tanımlı değil."
        )

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{GEMINI_MODEL}:generateContent"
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
                        "text": prompt
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 14000
        }

        # Google Search Grounding kapalı.
        # Gemini 3+ ücretsiz API planında kullanmıyoruz.
    }

    response = post_with_transient_retries(
        url,
        headers=headers,
        payload=payload,
        engine="GEMINI"
    )

    data = response.json()

    candidates = data.get("candidates") or []

    if not candidates:

        raise RuntimeError(
            "GEMINI: cevap adayı yok: "
            + json.dumps(
                data,
                ensure_ascii=False
            )[:1500]
        )

    candidate = candidates[0]

    parts = (
        candidate.get("content") or {}
    ).get("parts") or []

    text = "\n".join(
        p.get("text", "")
        for p in parts
        if isinstance(p, dict)
    ).strip()

    if not text:

        raise RuntimeError(
            "GEMINI: metin cevabı boş. "
            f"finishReason={candidate.get('finishReason')}"
        )

    if candidate.get("finishReason") == "MAX_TOKENS":

        text += (
            "\n\n[UYARI: Gemini yanıtı token sınırında "
            "kesilmiş olabilir.]"
        )

    return text


# ============================================================
# 6. OPENROUTER API
# ============================================================

def call_openrouter(
    messages: list[dict[str, str]],
    max_tokens: int = 12000
) -> str:

    if not OPENROUTER_API_KEY:

        raise RuntimeError(
            "OPENROUTER_API_KEY GitHub Secret tanımlı değil."
        )

    url = (
        "https://openrouter.ai/api/v1/chat/completions"
    )

    headers = {
        "Authorization": (
            f"Bearer {OPENROUTER_API_KEY}"
        ),
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/",
        "X-Title": "Quantitative Risk Engine V7.1"
    }

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": max_tokens
    }

    response = post_with_transient_retries(
        url,
        headers=headers,
        payload=payload,
        engine="OPENROUTER"
    )

    data = response.json()

    choices = data.get("choices") or []

    if not choices:

        raise RuntimeError(
            "OPENROUTER: cevap seçeneği yok: "
            + json.dumps(
                data,
                ensure_ascii=False
            )[:1500]
        )

    message = choices[0].get("message") or {}

    content = message.get("content")

    if isinstance(content, list):

        content = "\n".join(
            x.get("text", "")
            for x in content
            if isinstance(x, dict)
        )

    if not isinstance(content, str) or not content.strip():

        raise RuntimeError(
            "OPENROUTER: metin cevabı boş."
        )

    return content.strip()


# ============================================================
# 7. JSON AYRIŞTIRMA
# ============================================================

def extract_machine_json(
    text: str
) -> dict[str, Any] | None:

    blocks = re.findall(
        r"```json\s*(.*?)\s*```",
        text,
        re.I | re.S
    )

    for block in blocks:

        start = block.find("{")

        if start < 0:
            continue

        try:

            parsed, _ = json.JSONDecoder().raw_decode(
                block[start:]
            )

            if (
                isinstance(parsed, dict)
                and isinstance(parsed.get("matches"), list)
            ):
                return parsed

        except json.JSONDecodeError:
            continue

    return None


def safe_float(
    value: Any,
    minimum: float | None = None,
    maximum: float | None = None
) -> float | None:

    if isinstance(value, bool):
        return None

    if not isinstance(value, (int, float)):
        return None

    result = float(value)

    if not np.isfinite(result):
        return None

    if minimum is not None and result < minimum:
        return None

    if maximum is not None and result > maximum:
        return None

    return result


# ============================================================
# 8. TEKRARLANABİLİR SİMÜLASYON TOHUMU
# ============================================================

def stable_seed(
    match: dict[str, Any]
) -> int:

    key = (
        f"{match.get('match_id')}|"
        f"{match.get('home')}|"
        f"{match.get('away')}|"
        f"{datetime.now(timezone.utc).date()}"
    )

    return int(
        hashlib.sha256(
            key.encode("utf-8")
        ).hexdigest()[:8],
        16
    )


# ============================================================
# 9. FUTBOL VE BASKETBOL SİMÜLASYONLARI
# ============================================================

def simulate_match(
    match: dict[str, Any]
) -> dict[str, Any] | None:

    sport = str(
        match.get("sport", "")
    ).lower()

    quality = safe_float(
        match.get("data_quality"),
        0,
        100
    )

    home = str(
        match.get("home") or "Ev sahibi"
    )

    away = str(
        match.get("away") or "Deplasman"
    )

    if quality is None:
        quality = 0.0

    rng = np.random.default_rng(
        stable_seed(match)
    )

    result = {
        "home": home,
        "away": away,
        "sport": sport,
        "data_quality": quality
    }

    # ---------------- FUTBOL ----------------

    if sport == "football":

        lh = safe_float(
            match.get("home_lambda"),
            0.05,
            6.0
        )

        la = safe_float(
            match.get("away_lambda"),
            0.05,
            6.0
        )

        if lh is None or la is None:
            return None

        h = rng.poisson(
            lh,
            MONTE_CARLO_N
        )

        a = rng.poisson(
            la,
            MONTE_CARLO_N
        )

        diff = h - a

        result["monte_carlo"] = {
            "runs": MONTE_CARLO_N,
            "home_win": round(
                float(np.mean(diff > 0)), 5
            ),
            "draw": round(
                float(np.mean(diff == 0)), 5
            ),
            "away_win": round(
                float(np.mean(diff < 0)), 5
            ),
            "over_2_5": round(
                float(np.mean(h + a > 2.5)), 5
            ),
            "btts": round(
                float(np.mean((h > 0) & (a > 0))), 5
            ),
            "model": (
                "Bağımsız Poisson; "
                "Dixon-Coles uygulanmadı."
            )
        }

        stress_lh = np.clip(
            rng.normal(
                lh,
                max(lh * 0.15, 0.05),
                STRESS_TEST_N
            ),
            0.05,
            6.0
        )

        stress_la = np.clip(
            rng.normal(
                la,
                max(la * 0.15, 0.05),
                STRESS_TEST_N
            ),
            0.05,
            6.0
        )

        sh = rng.poisson(stress_lh)
        sa = rng.poisson(stress_la)

        sd = sh - sa

        result["stress_test"] = {
            "runs": STRESS_TEST_N,
            "home_win": round(
                float(np.mean(sd > 0)), 5
            ),
            "draw": round(
                float(np.mean(sd == 0)), 5
            ),
            "away_win": round(
                float(np.mean(sd < 0)), 5
            ),
            "assumption": (
                "Her iki gol beklentisine bağımsız "
                "yaklaşık ±%15 belirsizlik."
            )
        }

    # ---------------- BASKETBOL ----------------

    elif sport == "basketball":

        hm = safe_float(
            match.get("home_mean"),
            40,
            200
        )

        am = safe_float(
            match.get("away_mean"),
            40,
            200
        )

        sd = safe_float(
            match.get("margin_sd"),
            1,
            40
        )

        if hm is None or am is None or sd is None:
            return None

        margin = rng.normal(
            hm - am,
            sd,
            MONTE_CARLO_N
        )

        result["monte_carlo"] = {
            "runs": MONTE_CARLO_N,
            "home_win": round(
                float(np.mean(margin > 0)), 5
            ),
            "away_win": round(
                float(np.mean(margin < 0)), 5
            ),
            "expected_margin": round(
                float(hm - am), 2
            ),
            "model": (
                "Normal sayı farkı yaklaşımı; "
                "uzatma/beraberlik pazarı modellenmedi."
            )
        }

        stress_sd = rng.uniform(
            sd * 0.85,
            sd * 1.15,
            STRESS_TEST_N
        )

        stress_mean = rng.normal(
            hm - am,
            max(abs(hm - am) * 0.05, 0.5),
            STRESS_TEST_N
        )

        stress_margin = rng.normal(
            stress_mean,
            stress_sd
        )

        result["stress_test"] = {
            "runs": STRESS_TEST_N,
            "home_win": round(
                float(np.mean(stress_margin > 0)), 5
            ),
            "away_win": round(
                float(np.mean(stress_margin < 0)), 5
            ),
            "assumption": (
                "Beklenen marjda yaklaşık ±%5, "
                "standart sapmada ±%15 stres."
            )
        }

    else:
        return None

    # ---------------- BOOTSTRAP ----------------

    historical = match.get("historical_values")

    if isinstance(historical, list) and len(historical) >= 5:

        values = np.array(
            [
                x for x in historical
                if safe_float(x) is not None
            ],
            dtype=float
        )

        if len(values) >= 5:

            samples = rng.choice(
                values,
                size=(BOOTSTRAP_N, len(values)),
                replace=True
            )

            means = samples.mean(axis=1)

            result["bootstrap"] = {
                "runs": BOOTSTRAP_N,
                "observations": int(len(values)),
                "mean": round(
                    float(means.mean()), 3
                ),
                "ci_2_5": round(
                    float(np.quantile(means, 0.025)), 3
                ),
                "ci_97_5": round(
                    float(np.quantile(means, 0.975)), 3
                ),
                "note": (
                    "Yalnızca sağlanan tarihsel gözlemlerden; "
                    "veri kaynağı ayrıca doğrulanmalı."
                )
            }

        else:

            result["bootstrap"] = {
                "status": "En az 5 sayısal gözlem yok."
            }

    else:

        result["bootstrap"] = {
            "status": (
                "En az 5 tarihsel gözlem sağlanmadı."
            )
        }

    result["simulation_caveat"] = (
        "Simülasyon model girdilerine bağlıdır; "
        "girdilerin doğruluğunu bağımsız olarak kanıtlamaz."
    )

    return result


# ============================================================
# 10. TAHMİN GEÇMİŞİ
# ============================================================

def append_predictions(
    matches: list[dict[str, Any]],
    simulations: list[dict[str, Any]],
    run_id: str
) -> int:

    sim_by_key = {
        (
            x.get("home"),
            x.get("away"),
            x.get("sport")
        ): x
        for x in simulations
    }

    count = 0

    PREDICTIONS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with PREDICTIONS_FILE.open(
        "a",
        encoding="utf-8"
    ) as f:

        for match in matches:

            if not isinstance(match, dict):
                continue

            key = (
                str(match.get("home") or "Ev sahibi"),
                str(match.get("away") or "Deplasman"),
                str(match.get("sport", "")).lower()
            )

            row = {
                "run_id": run_id,
                "recorded_at": datetime.now(
                    timezone.utc
                ).isoformat(),
                "match": match,
                "simulation": sim_by_key.get(key),
                "tracking_note": (
                    "ROI ve CLV değerlendirmesi için "
                    "gerçek sonuç ve kapanış oranı ayrıca eklenmelidir."
                )
            }

            f.write(
                json.dumps(
                    row,
                    ensure_ascii=False
                ) + "\n"
            )

            count += 1

    return count


# ============================================================
# 11. TELEGRAM
# ============================================================

def split_message(
    text: str,
    limit: int = MAX_TELEGRAM_CHARS
) -> list[str]:

    chunks = []

    remaining = text.strip()

    while len(remaining) > limit:

        cut = remaining.rfind(
            "\n",
            0,
            limit
        )

        if cut < limit // 2:
            cut = limit

        chunks.append(
            remaining[:cut]
        )

        remaining = remaining[cut:].lstrip()

    if remaining:
        chunks.append(remaining)

    return chunks


def send_telegram(text: str) -> None:

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:

        raise RuntimeError(
            "Telegram token veya chat ID tanımlı değil."
        )

    url = (
        f"https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    for index, chunk in enumerate(
        split_message(text),
        start=1
    ):

        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": chunk,
            "disable_web_page_preview": True
        }

        last_error = None

        for attempt in range(1, 4):

            try:

                response = SESSION.post(
                    url,
                    json=payload,
                    timeout=30
                )

                if (
                    response.ok
                    and response.json().get("ok") is True
                ):
                    last_error = None
                    break

                last_error = response_error(response)

            except (
                requests.RequestException,
                ValueError
            ) as exc:

                last_error = str(exc)

            if attempt < 3:
                time.sleep(attempt * 2)

        if last_error:

            raise RuntimeError(
                f"Telegram parça {index} gönderilemedi: "
                f"{last_error}"
            )


# ============================================================
# 12. ANA ANALİZ AKIŞI
# ============================================================

def main() -> int:

    started = datetime.now(timezone.utc)

    run_id = started.strftime(
        "%Y%m%dT%H%M%SZ"
    )

    memory = load_memory()

    memory["test_day"] = int(
        memory.get("test_day", 0)
    ) + 1

    day_number = memory["test_day"]

    print(
        f"[{now_local_label()}] "
        f"QUANTITATIVE RISK ENGINE V7.1 başlatıldı. "
        f"Gün={day_number}"
    )

    try:

        prompt = (
            load_prompt()
            + MACHINE_INSTRUCTIONS
        )

    except Exception as exc:

        print(f"PROMPT HATASI: {exc}")
        return 1

    # --------------------------------------------------------
    # GEMINI ANA MOTOR
    # --------------------------------------------------------

    gemini_text = None
    gemini_error = None

    try:

        gemini_text = call_gemini(prompt)

        print(
            f"[{now_local_label()}] "
            f"GEMINI BAŞARILI ({GEMINI_MODEL})"
        )

    except Exception as exc:

        gemini_error = str(exc)

        print(
            f"[{now_local_label()}] "
            f"GEMINI BAŞARISIZ: {gemini_error}"
        )

    # --------------------------------------------------------
    # OPENROUTER İKİNCİ MOTOR / YEDEK MOTOR
    # --------------------------------------------------------

    openrouter_text = None
    openrouter_error = None

    try:

        if gemini_text:

            messages = [
                {
                    "role": "system",
                    "content": (
                        "Sen eleştirel bir risk denetçisisin. "
                        "İlk modelin veri, matematik, oran, pazar "
                        "ve belirsizlik hatalarını bul. "
                        "Kaynak doğrulaması yapmadıysan yaptığını "
                        "iddia etme. Bu işlem bağımsız veri "
                        "doğrulaması değildir."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        "V7.1 analizini denetle.\n\n"
                        + gemini_text[:50000]
                    )
                }
            ]

            openrouter_text = call_openrouter(
                messages,
                max_tokens=7000
            )

            print(
                f"[{now_local_label()}] "
                "OPENROUTER DENETİMİ BAŞARILI"
            )

        else:

            messages = [
                {
                    "role": "system",
                    "content": (
                        "Sen QUANTITATIVE RISK ENGINE V7.1 "
                        "analiz motorusun. İhtiyatlı rapor hazırla. "
                        "Gerçek zamanlı web erişimin yoksa güncel "
                        "fikstür, kadro, oran veya kaynak kontrolü "
                        "yaptığını iddia etme. Eksik verileri açıkça "
                        "belirt. Veri uydurma. Güvenilir fırsat "
                        "yoksa BAHİS YOK de. Sonuna MACHINE_DATA_JSON "
                        "şemasına uygun JSON ekle."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]

            openrouter_text = call_openrouter(
                messages,
                max_tokens=12000
            )

            print(
                f"[{now_local_label()}] "
                "OPENROUTER YEDEK ANALİZİ BAŞARILI"
            )

    except Exception as exc:

        openrouter_error = str(exc)

        print(
            f"[{now_local_label()}] "
            f"OPENROUTER BAŞARISIZ: {openrouter_error}"
        )

    # --------------------------------------------------------
    # İKİ MOTOR DA BAŞARISIZ
    # --------------------------------------------------------

    if not gemini_text and not openrouter_text:

        failure = (
            "QUANTITATIVE RISK ENGINE V7.1 — ANALİZ BAŞARISIZ\n\n"
            f"Zaman: {now_local_label()}\n\n"
            f"Gemini: {gemini_error}\n\n"
            f"OpenRouter: {openrouter_error}\n\n"
            "Analiz tamamlanmış gibi kaydedilmedi."
        )

        try:
            send_telegram(failure)

        except Exception as tg_exc:

            print(
                "TELEGRAM HATA BİLDİRİMİ GÖNDERİLEMEDİ: "
                f"{tg_exc}"
            )

        memory.setdefault("runs", []).append({
            "run_id": run_id,
            "status": "FAILED",
            "gemini_error": gemini_error,
            "openrouter_error": openrouter_error
        })

        memory["runs"] = memory["runs"][-100:]

        atomic_write_json(
            MEMORY_FILE,
            memory
        )

        print(
            f"[{now_local_label()}] "
            "MEMORY KAYDEDİLDİ. ANALİZ BAŞARISIZ."
        )

        return 1

    # --------------------------------------------------------
    # MOTOR DURUMU
    # --------------------------------------------------------

    if gemini_text and openrouter_text:

        status = "SUCCESS_BOTH"

        base_text = gemini_text

        final_text = (
            base_text
            + "\n\n---\n"
            + "## İkinci modelin eleştirel denetimi\n\n"
            + openrouter_text
        )

        engine_note = (
            "Gemini ana analiz + OpenRouter denetimi. "
            "Model uzlaşması bağımsız veri doğrulaması değildir."
        )

    elif gemini_text:

        status = "DEGRADED_GEMINI_ONLY"

        base_text = gemini_text

        final_text = (
            base_text
            + "\n\n---\n"
            + "## Motor durumu\n"
            + "OpenRouter denetimi başarısız: "
            + str(openrouter_error)
        )

        engine_note = (
            "Yalnızca Gemini başarılı; ikinci model denetimi yok."
        )

    else:

        status = "DEGRADED_OPENROUTER_ONLY"

        base_text = openrouter_text or ""

        final_text = (
            "# Yedek motor raporu\n\n"
            + base_text
            + "\n\n---\n"
            + "## Motor durumu\n"
            + "Gemini başarısız: "
            + str(gemini_error)
        )

        engine_note = (
            "Yalnızca OpenRouter yedek analizi başarılı."
        )

    # --------------------------------------------------------
    # MAKİNE VERİSİ VE SİMÜLASYONLAR
    # --------------------------------------------------------

    machine_data = (
        extract_machine_json(base_text)
        or extract_machine_json(openrouter_text or "")
    )

    matches = (
        machine_data.get("matches", [])
        if machine_data
        else []
    )

    simulations = []
    skipped = 0

    for match in matches:

        if isinstance(match, dict):

            sim = simulate_match(match)

            if sim:
                simulations.append(sim)
            else:
                skipped += 1

    if simulations:

        final_text += (
            "\n\n---\n"
            "## Python simülasyon sonuçları\n\n"
        )

        final_text += (
            "Bu simülasyonlar sağlanan sayısal girdilerle "
            "gerçekten çalıştırıldı. Girdi doğruluğunu "
            "tek başına kanıtlamaz.\n\n"
        )

        for sim in simulations:

            final_text += (
                f"### {sim['home']} – {sim['away']} "
                f"({sim['sport']})\n"
            )

            final_text += (
                "```json\n"
                + json.dumps(
                    sim,
                    ensure_ascii=False,
                    indent=2
                )
                + "\n```\n\n"
            )

    else:

        final_text += (
            "\n\n---\n"
            "## Python simülasyon durumu\n\n"
            "Simülasyon çalıştırılmadı: geçerli makine JSON'u "
            "veya gerekli sayısal girdiler bulunamadı.\n"
        )

    if skipped:

        final_text += (
            f"\n{skipped} maçta gerekli sayısal "
            "parametreler eksik olduğu için simülasyon atlandı.\n"
        )

    # --------------------------------------------------------
    # RAPOR KAYDI
    # --------------------------------------------------------

    header = (
        "# QUANTITATIVE RISK ENGINE V7.1\n\n"
        f"- Tarih/saat: {now_local_label()}\n"
        f"- Çalışma: {run_id}\n"
        f"- Gün: {day_number}\n"
        f"- Durum: {status}\n"
        f"- Motor bilgisi: {engine_note}\n"
        "- Veri erişimi: Bu betik kendi başına canlı web "
        "veya spor veri API'si taraması yapmaz. Güncel veriler "
        "bağımsız olarak sağlanmadıysa güncelmiş gibi sunulmaz.\n\n"
    )

    report = (
        header
        + final_text.strip()
        + "\n"
    )

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report_path = REPORTS_DIR / (
        f"{datetime.now(ZoneInfo('Europe/Istanbul')).strftime('%Y-%m-%d')}"
        f"_{run_id}.md"
    )

    report_path.write_text(
        report,
        encoding="utf-8"
    )

    prediction_count = (
        append_predictions(
            matches,
            simulations,
            run_id
        )
        if matches
        else 0
    )

    memory.setdefault("runs", []).append({
        "run_id": run_id,
        "status": status,
        "report": str(
            report_path.relative_to(ROOT)
        ),
        "matches_in_json": len(matches),
        "simulations_run": len(simulations),
        "predictions_logged": prediction_count,
        "gemini_error": gemini_error,
        "openrouter_error": openrouter_error
    })

    memory["runs"] = memory["runs"][-100:]

    memory["last_status"] = status
    memory["last_run_utc"] = started.isoformat()

    atomic_write_json(
        MEMORY_FILE,
        memory
    )

    print(
        f"[{now_local_label()}] "
        f"RAPOR KAYDEDİLDİ: {report_path}"
    )

    print(
        f"[{now_local_label()}] MEMORY KAYDEDİLDİ."
    )

    # --------------------------------------------------------
    # TELEGRAM GÖNDERİMİ
    # --------------------------------------------------------

    try:

        send_telegram(report)

        print(
            f"[{now_local_label()}] "
            "TELEGRAM GÖNDERİMİ BAŞARILI."
        )

    except Exception as exc:

        print(
            f"[{now_local_label()}] "
            f"TELEGRAM GÖNDERİMİ BAŞARISIZ: {exc}"
        )

        return 1

    print(
        f"[{now_local_label()}] "
        f"ANALİZ TAMAMLANDI: {status}. "
        f"Simülasyon={len(simulations)}, "
        f"atlanan={skipped}."
    )

    return 0


# ============================================================
# 13. PROGRAM BAŞLANGICI
# ============================================================

if __name__ == "__main__":

    try:

        sys.exit(main())

    except Exception as exc:

        print(
            f"BEKLENMEYEN KRİTİK HATA: "
            f"{type(exc).__name__}: {exc}"
        )

        sys.exit(1)
