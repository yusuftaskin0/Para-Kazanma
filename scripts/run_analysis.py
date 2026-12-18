
#!/usr/bin/env python3
"""QUANTITATIVE RISK ENGINE V7.1"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import hashlib
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from typing import Any

import requests
import numpy as np

from sportscore_client import SportScoreClient


# ============================================================
# 1. AYARLAR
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
    "gemini-2.5-flash"
).strip()

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openrouter/free"
).strip()

HTTP_TIMEOUT = int(os.getenv("HTTP_TIMEOUT", "45"))

LOCAL_TZ = ZoneInfo("Europe/Istanbul")

MAX_MATCHES = 6
FIXTURE_LIMIT = 100

MONTE_CARLO_N = 500_000
STRESS_TEST_N = 250_000
BOOTSTRAP_N = 50_000

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "QuantitativeRiskEngine/7.1",
    "Accept": "application/json"
})


# ============================================================
# 2. ZAMAN VE DOSYA İŞLEMLERİ
# ============================================================

def now_local() -> datetime:
    return datetime.now(LOCAL_TZ)


def now_label() -> str:
    return now_local().strftime("%Y-%m-%d %H:%M:%S %Z")


def atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    temp.replace(path)


def load_memory() -> dict[str, Any]:
    if not MEMORY_FILE.exists():
        return {"test_day": 0, "runs": []}

    try:
        data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {
            "test_day": 0,
            "runs": []
        }
    except (OSError, json.JSONDecodeError):
        return {
            "test_day": 0,
            "runs": [],
            "memory_recovery_warning": "Önceki memory.json okunamadı."
        }


def load_prompt() -> str:
    if not PROMPT_FILE.exists():
        raise FileNotFoundError(f"Prompt bulunamadı: {PROMPT_FILE}")

    value = PROMPT_FILE.read_text(encoding="utf-8").strip()

    if not value:
        raise ValueError("prompt.md boş.")

    return value


# ============================================================
# 3. GENEL YARDIMCILAR
# ============================================================

def safe_float(
    value: Any,
    minimum: float | None = None,
    maximum: float | None = None
) -> float | None:

    if isinstance(value, bool):
        return None

    if not isinstance(value, (int, float)):
        return None

    value = float(value)

    if not np.isfinite(value):
        return None

    if minimum is not None and value < minimum:
        return None

    if maximum is not None and value > maximum:
        return None

    return value


def extract_list(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)]

    if isinstance(data, dict):
        for key in ("matches", "fixtures", "data", "results"):
            value = data.get(key)
            if isinstance(value, list):
                return [x for x in value if isinstance(x, dict)]

    return []


def parse_match_time(match: dict[str, Any]) -> datetime | None:
    raw = (
        match.get("time")
        or match.get("start_time")
        or match.get("kickoff")
        or match.get("date")
    )

    if not isinstance(raw, str):
        return None

    try:
        value = datetime.fromisoformat(raw.replace("Z", "+00:00"))

        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)

    except ValueError:
        return None


def match_slug(match: dict[str, Any]) -> str | None:
    slug = match.get("slug") or match.get("match_slug")

    if isinstance(slug, str) and slug.strip():
        return slug.strip()

    url = match.get("url")

    if isinstance(url, str):
        parts = [x for x in url.split("/") if x]
        if parts:
            return parts[-1]

    return None


def match_identifier(match: dict[str, Any]) -> str:
    return str(
        match.get("id")
        or match.get("match_id")
        or match.get("slug")
        or match.get("url")
        or ""
    )


def status_is_upcoming(match: dict[str, Any]) -> bool:
    status = str(match.get("status", "")).lower()
    status_text = str(match.get("status_text", "")).lower()

    excluded = (
        "postponed",
        "cancelled",
        "canceled",
        "abandoned",
        "interrupted",
        "suspended",
        "finished",
        "completed"
    )

    if any(word in status_text for word in excluded):
        return False

    return status in ("upcoming", "scheduled", "not_started")


# ============================================================
# 4. SPORTSCORE FİKSTÜR TARAMASI
# ============================================================

def fetch_daily_fixtures(
    sport: str,
    utc_date: str
) -> list[dict[str, Any]]:

    url = "https://sportscore.com/api/v1/fixtures/"

    params = {
        "sport": sport,
        "date": utc_date,
        "limit": FIXTURE_LIMIT
    }

    response = SESSION.get(
        url,
        params=params,
        timeout=HTTP_TIMEOUT
    )

    response.raise_for_status()

    try:
        data = response.json()
    except ValueError as exc:
        raise RuntimeError(
            f"SportScore geçersiz JSON döndürdü: {sport} {utc_date}"
        ) from exc

    matches = extract_list(data)

    if not matches:
        if isinstance(data, dict):
            error = data.get("error") or data.get("message")
            if error:
                raise RuntimeError(str(error))

    return matches


def get_required_utc_dates() -> list[str]:
    """
    Türkiye'de bugün ve yarını kapsayan UTC tarihlerini üretir.
    Türkiye UTC+3 olduğu için UTC tarih sınırı farklı olabilir.
    """

    local_today = now_local().date()
    start_local = datetime.combine(
        local_today,
        datetime.min.time(),
        tzinfo=LOCAL_TZ
    )

    end_local = start_local + timedelta(days=2)

    start_utc = start_local.astimezone(timezone.utc)
    end_utc = end_local.astimezone(timezone.utc)

    dates = []
    current = start_utc.date()
    last = end_utc.date()

    while current <= last:
        dates.append(current.isoformat())
        current += timedelta(days=1)

    return dates


def collect_fixtures() -> list[dict[str, Any]]:
    dates = get_required_utc_dates()
    collected: dict[tuple[str, str], dict[str, Any]] = {}

    print("SportScore fikstür taraması başlıyor.")
    print("UTC tarihler:", ", ".join(dates))

    for sport in ("football", "basketball"):
        for utc_date in dates:
            try:
                fixtures = fetch_daily_fixtures(sport, utc_date)

                print(
                    f"{sport} | {utc_date}: "
                    f"{len(fixtures)} kayıt"
                )

                for item in fixtures:
                    item["sport"] = sport

                    identifier = match_identifier(item)

                    if not identifier:
                        continue

                    collected[(sport, identifier)] = item

            except Exception as exc:
                print(
                    f"FİKSTÜR HATASI | {sport} | "
                    f"{utc_date}: {exc}"
                )

    today = now_local().date()
    tomorrow = today + timedelta(days=1)

    eligible = []

    for match in collected.values():
        kickoff = parse_match_time(match)

        if kickoff is None:
            continue

        local_kickoff = kickoff.astimezone(LOCAL_TZ)

        if local_kickoff.date() not in (today, tomorrow):
            continue

        if local_kickoff <= now_local():
            continue

        if not status_is_upcoming(match):
            continue

        if not match.get("home") or not match.get("away"):
            continue

        match["_kickoff_local"] = local_kickoff.isoformat()
        match["_fixture_verified"] = True

        eligible.append(match)

    eligible.sort(
        key=lambda x: x["_kickoff_local"]
    )

    print(
        f"Türkiye saatine göre uygun gelecek maç: "
        f"{len(eligible)}"
    )

    return eligible[:MAX_MATCHES]


# ============================================================
# 5. TEK MAÇ DETAYLARI
# ============================================================

def fetch_match_details(
    client: SportScoreClient,
    match: dict[str, Any]
) -> dict[str, Any]:

    sport = str(match.get("sport", "football"))

    identifier = (
        match.get("id")
        or match.get("match_id")
    )

    slug = match_slug(match)

    try:
        if identifier:
            details = client.get_match_details(
                sport=sport,
                match_id=str(identifier)
            )
        elif slug:
            details = client.get_match_details(
                sport=sport,
                slug=slug
            )
        else:
            return {
                "detail_status": "UNAVAILABLE",
                "detail_error": "Maç ID veya slug bulunamadı."
            }

        if isinstance(details, dict):
            return {
                "detail_status": "SUCCESS",
                "detail_data": details
            }

        return {
            "detail_status": "INVALID_RESPONSE",
            "detail_data": None
        }

    except Exception as exc:
        return {
            "detail_status": "FAILED",
            "detail_error": str(exc)
        }


# ============================================================
# 6. VERİ KALİTESİ KAPISI
# ============================================================

def contains_any_key(data: Any, keys: set[str]) -> bool:
    if isinstance(data, dict):
        for key, value in data.items():
            if str(key).lower() in keys and value not in (None, "", [], {}):
                return True

            if contains_any_key(value, keys):
                return True

    elif isinstance(data, list):
        return any(contains_any_key(x, keys) for x in data)

    return False


def calculate_data_quality(
    match: dict[str, Any],
    detail_result: dict[str, Any]
) -> tuple[int, list[str]]:
    """
    Bu puan kaynakta gerçekten bulunan alanlara göre hesaplanır.
    AI modelinin kendi verdiği kalite puanı kullanılmaz.
    """

    score = 0
    notes = []

    if match.get("home") and match.get("away"):
        score += 15
    else:
        notes.append("Takım bilgisi eksik.")

    if parse_match_time(match):
        score += 15
    else:
        notes.append("Başlangıç zamanı doğrulanamadı.")

    if match.get("competition"):
        score += 10
    else:
        notes.append("Organizasyon bilgisi eksik.")

    if match.get("_fixture_verified") is True:
        score += 10
    else:
        notes.append("Fikstür doğrulaması eksik.")

    detail = detail_result.get("detail_data")

    if detail_result.get("detail_status") == "SUCCESS":
        score += 10
    else:
        notes.append("Tek maç detay verisi alınamadı.")

    if contains_any_key(
        detail,
        {
            "statistics",
            "team_stats",
            "team_statistics",
            "stats"
        }
    ):
        score += 10
    else:
        notes.append("Maç istatistikleri bulunamadı.")

    if contains_any_key(
        detail,
        {
            "lineups",
            "lineup",
            "starting_lineups",
            "players"
        }
    ):
        score += 10
    else:
        notes.append("Kadro bilgisi bulunamadı.")

    if contains_any_key(
        detail,
        {
            "odds",
            "bookmakers",
            "markets"
        }
    ):
        score += 10
    else:
        notes.append("Oran bilgisi bulunamadı.")

    if contains_any_key(
        detail,
        {
            "form",
            "last_matches",
            "recent_matches",
            "h2h"
        }
    ):
        score += 10
    else:
        notes.append("Form/geçmiş maç verisi bulunamadı.")

    return min(score, 100), notes


# ============================================================
# 7. ANALİZ VERİSİNİ HAZIRLAMA
# ============================================================

def prepare_analysis_data(
    fixtures: list[dict[str, Any]],
    client: SportScoreClient
) -> list[dict[str, Any]]:

    prepared = []

    for index, match in enumerate(fixtures, start=1):
        print(
            f"Maç detayı alınıyor ({index}/{len(fixtures)}): "
            f"{match.get('home')} - {match.get('away')}"
        )

        details = fetch_match_details(client, match)

        quality, notes = calculate_data_quality(
            match,
            details
        )

        prepared.append({
            "fixture": match,
            "details": details,
            "data_quality": quality,
            "data_notes": notes
        })

        print(
            f"Veri kalitesi: {quality}/100"
        )

    return prepared


# ============================================================
# 8. MODEL İÇİN VERİ TALİMATI
# ============================================================

def build_analysis_prompt(
    base_prompt: str,
    prepared: list[dict[str, Any]]
) -> str:

    source_data = []

    for item in prepared:
        source_data.append({
            "fixture": item["fixture"],
            "match_details": item["details"],
            "python_data_quality": item["data_quality"],
            "python_data_notes": item["data_notes"],
            "python_bet_gate": (
                "ELIGIBLE_FOR_FURTHER_REVIEW"
                if item["data_quality"] >= 80
                else "NO_BET_DATA_QUALITY_BELOW_80"
            )
        })

    instructions = r"""

--- ZORUNLU GERÇEK VERİ KURALLARI ---

Aşağıdaki SportScore verileri bu çalıştırmada API'den alınmıştır.

1. Yalnızca verilen maçları analiz et.
2. Fikstür dışından maç ekleme.
3. Başlamış, bitmiş, ertelenmiş veya iptal edilmiş maçı önerme.
4. Python tarafından hesaplanan veri kalitesi puanını değiştirme.
5. Python veri kalitesi 80/100 altındaysa kesinlikle BAHİS YOK.
6. Eksik xG, sakatlık, kadro, oran, form veya istatistikleri uydurma.
7. Bir maçın detay verisi eksikse bunu açıkça belirt.
8. SportScore'da bulunmayan bilgiyi doğrulanmış gibi gösterme.
9. Model parametreleri için kaynakta dayanak yoksa null kullan.
10. Gerçek oran yoksa EV hesaplama.
11. Gerçek sayısal girdiler yoksa simülasyon sonucu uydurma.
12. Gemini veya OpenRouter'ın kendi kalite puanı Python puanının yerine geçemez.

Her maç için MACHINE_DATA_JSON üret.

Şema:

{
  "matches": [
    {
      "match_id": "kaynak maç ID veya slug",
      "sport": "football veya basketball",
      "home": "ev sahibi",
      "away": "deplasman",
      "data_quality": null,
      "home_lambda": null,
      "away_lambda": null,
      "home_mean": null,
      "away_mean": null,
      "margin_sd": null,
      "historical_values": [],
      "market_odds": {},
      "model_probabilities": {},
      "recommendation": "BAHİS YOK",
      "model_input_sources": []
    }
  ]
}

Model parametreleri kaynakta yoksa null kalmalıdır.
"""

    return (
        base_prompt
        + "\n\n"
        + instructions
        + "\n\n--- SPORTScore API VERİLERİ ---\n"
        + json.dumps(
            source_data,
            ensure_ascii=False,
            indent=2
        )
    )


# ============================================================
# 9. HTTP VE AI BAĞLANTILARI
# ============================================================

def post_json(
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
    engine: str
) -> dict[str, Any]:

    for attempt in range(2):
        try:
            response = SESSION.post(
                url,
                headers=headers,
                json=payload,
                timeout=HTTP_TIMEOUT
            )
        except requests.RequestException as exc:
            if attempt == 0:
                time.sleep(2)
                continue
            raise RuntimeError(f"{engine} bağlantı hatası: {exc}") from exc

        if response.status_code == 429:
            raise RuntimeError(
                f"{engine} kota sınırına ulaştı. "
                "Otomatik tekrar yapılmadı."
            )

        if response.status_code in (500, 502, 503, 504) and attempt == 0:
            time.sleep(2)
            continue

        if not response.ok:
            raise RuntimeError(
                f"{engine} HTTP {response.status_code}: "
                f"{response.text[:1500]}"
            )

        try:
            return response.json()
        except ValueError as exc:
            raise RuntimeError(
                f"{engine} geçersiz JSON döndürdü."
            ) from exc

    raise RuntimeError(f"{engine} isteği başarısız.")


def call_gemini(prompt: str) -> str:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY tanımlı değil.")

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{GEMINI_MODEL}:generateContent"
    )

    data = post_json(
        url,
        {
            "x-goog-api-key": GEMINI_API_KEY,
            "Content-Type": "application/json"
        },
        {
            "contents": [{
                "role": "user",
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 14000
            }
        },
        "GEMINI"
    )

    candidates = data.get("candidates") or []

    if not candidates:
        raise RuntimeError("Gemini cevap adayı döndürmedi.")

    parts = (
        candidates[0].get("content") or {}
    ).get("parts") or []

    text = "\n".join(
        p.get("text", "")
        for p in parts
        if isinstance(p, dict)
    ).strip()

    if not text:
        raise RuntimeError("Gemini metin cevabı boş.")

    return text


def call_openrouter(
    messages: list[dict[str, str]],
    max_tokens: int = 12000
) -> str:

    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY tanımlı değil.")

    data = post_json(
        "https://openrouter.ai/api/v1/chat/completions",
        {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/",
            "X-Title": "Quantitative Risk Engine V7.1"
        },
        {
            "model": OPENROUTER_MODEL,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": max_tokens
        },
        "OPENROUTER"
    )

    choices = data.get("choices") or []

    if not choices:
        raise RuntimeError("OpenRouter cevap döndürmedi.")

    content = (
        choices[0].get("message") or {}
    ).get("content")

    if isinstance(content, list):
        content = "\n".join(
            x.get("text", "")
            for x in content
            if isinstance(x, dict)
        )

    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("OpenRouter cevabı boş.")

    return content.strip()


# ============================================================
# 10. JSON AYRIŞTIRMA
# ============================================================

def extract_machine_json(text: str | None) -> dict[str, Any] | None:
    if not text:
        return None

    blocks = re.findall(
        r"```json\s*(.*?)\s*```",
        text,
        re.I | re.S
    )

    for block in blocks:
        try:
            data = json.loads(block)

            if isinstance(data, dict) and isinstance(
                data.get("matches"), list
            ):
                return data

        except json.JSONDecodeError:
            continue

    return None


# ============================================================
# 11. SİMÜLASYON
# ============================================================

def stable_seed(match: dict[str, Any]) -> int:
    key = (
        f"{match.get('match_id')}|"
        f"{match.get('home')}|"
        f"{match.get('away')}|"
        f"{datetime.now(timezone.utc).date()}"
    )

    return int(
        hashlib.sha256(key.encode()).hexdigest()[:8],
        16
    )


def simulate_match(
    match: dict[str, Any],
    python_quality: int
) -> dict[str, Any] | None:
    """
    Yalnızca 80+ kalite ve geçerli sayısal girdilerde çalışır.
    Kaynak dayanağı olmayan AI girdileri simülasyon için yeterli değildir.
    """

    if python_quality < 80:
        return None

    sources = match.get("model_input_sources")

    if not isinstance(sources, list) or not sources:
        return None

    sport = str(match.get("sport", "")).lower()
    rng = np.random.default_rng(stable_seed(match))

    if sport == "football":
        lh = safe_float(match.get("home_lambda"), 0.05, 6)
        la = safe_float(match.get("away_lambda"), 0.05, 6)

        if lh is None or la is None:
            return None

        home_goals = rng.poisson(lh, MONTE_CARLO_N)
        away_goals = rng.poisson(la, MONTE_CARLO_N)
        difference = home_goals - away_goals

        return {
            "sport": sport,
            "home": match.get("home"),
            "away": match.get("away"),
            "runs": MONTE_CARLO_N,
            "home_win": float(np.mean(difference > 0)),
            "draw": float(np.mean(difference == 0)),
            "away_win": float(np.mean(difference < 0)),
            "over_2_5": float(np.mean(
                home_goals + away_goals > 2
            )),
            "btts": float(np.mean(
                (home_goals > 0) & (away_goals > 0)
            )),
            "method": "Independent Poisson"
        }

    if sport == "basketball":
        home_mean = safe_float(match.get("home_mean"), 40, 200)
        away_mean = safe_float(match.get("away_mean"), 40, 200)
        margin_sd = safe_float(match.get("margin_sd"), 1, 40)

        if None in (home_mean, away_mean, margin_sd):
            return None

        margin = rng.normal(
            home_mean - away_mean,
            margin_sd,
            MONTE_CARLO_N
        )

        return {
            "sport": sport,
            "home": match.get("home"),
            "away": match.get("away"),
            "runs": MONTE_CARLO_N,
            "home_win": float(np.mean(margin > 0)),
            "away_win": float(np.mean(margin < 0)),
            "expected_margin": home_mean - away_mean,
            "method": "Normal margin model"
        }

    return None


# ============================================================
# 12. TAHMİN GEÇMİŞİ
# ============================================================

def append_predictions(
    matches: list[dict[str, Any]],
    run_id: str
) -> int:

    PREDICTIONS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    count = 0

    with PREDICTIONS_FILE.open("a", encoding="utf-8") as file:
        for match in matches:
            file.write(
                json.dumps({
                    "run_id": run_id,
                    "recorded_at": datetime.now(
                        timezone.utc
                    ).isoformat(),
                    "match": match
                }, ensure_ascii=False) + "\n"
            )
            count += 1

    return count


# ============================================================
# 13. TELEGRAM
# ============================================================

def split_message(
    text: str,
    limit: int = 3500
) -> list[str]:

    chunks = []

    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)

        if cut < limit // 2:
            cut = limit

        chunks.append(text[:cut])
        text = text[cut:].lstrip()

    if text:
        chunks.append(text)

    return chunks


def send_telegram(text: str) -> None:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        raise RuntimeError("Telegram secret bilgileri eksik.")

    url = (
        "https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    for chunk in split_message(text):
        response = SESSION.post(
            url,
            json={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": chunk,
                "disable_web_page_preview": True
            },
            timeout=30
        )

        response.raise_for_status()

        if response.json().get("ok") is not True:
            raise RuntimeError("Telegram mesajı gönderilemedi.")


# ============================================================
# 14. ANA PROGRAM
# ============================================================

def main() -> int:

    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")

    memory = load_memory()

    print(
        f"[{now_label()}] "
        "QUANTITATIVE RISK ENGINE V7.1 başlıyor."
    )

    try:
        prompt = load_prompt()
    except Exception as exc:
        print("PROMPT HATASI:", exc)
        return 1

    client = SportScoreClient()

    try:
        fixtures = collect_fixtures()

        if not fixtures:
            report = (
                "# QUANTITATIVE RISK ENGINE V7.1\n\n"
                f"- Zaman: {now_label()}\n"
                "- Durum: NO_VERIFIED_FIXTURES\n\n"
                "Bugün ve yarın için doğrulanmış, "
                "gelecek maç bulunamadı veya API verisi alınamadı.\n\n"
                "**BUGÜN BAHİS YOK.**"
            )

            REPORTS_DIR.mkdir(parents=True, exist_ok=True)
            path = REPORTS_DIR / f"{run_id}.md"
            path.write_text(report, encoding="utf-8")

            send_telegram(report)

            memory.setdefault("runs", []).append({
                "run_id": run_id,
                "status": "NO_VERIFIED_FIXTURES"
            })
            memory["runs"] = memory["runs"][-100:]
            atomic_write_json(MEMORY_FILE, memory)

            return 0

        prepared = prepare_analysis_data(fixtures, client)

    except Exception as exc:
        print("SPORTSCORE HATASI:", exc)
        return 1

    finally:
        client.close()

    analysis_prompt = build_analysis_prompt(
        prompt,
        prepared
    )

    gemini_text = None
    openrouter_text = None
    gemini_error = None
    openrouter_error = None

    try:
        gemini_text = call_gemini(analysis_prompt)
        print("Gemini ana analizi başarılı.")
    except Exception as exc:
        gemini_error = str(exc)
        print("Gemini hatası:", exc)

    if gemini_text:
        try:
            openrouter_text = call_openrouter([
                {
                    "role": "system",
                    "content": (
                        "Bağımsız veri doğrulaması yaptığını iddia etme. "
                        "Verilen API verisi ve Python kalite puanlarını "
                        "esas al. Matematik, eksik veri ve risk "
                        "hatalarını eleştir. Veri uydurma."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        "Aşağıdaki analizi denetle:\n\n"
                        + gemini_text[:50000]
                    )
                }
            ], max_tokens=7000)

            print("OpenRouter denetimi başarılı.")

        except Exception as exc:
            openrouter_error = str(exc)
            print("OpenRouter hatası:", exc)

    elif OPENROUTER_API_KEY:
        try:
            openrouter_text = call_openrouter([
                {
                    "role": "system",
                    "content": (
                        "İhtiyatlı analiz hazırla. Yalnızca verilen "
                        "SportScore verisini kullan. Eksikleri belirt. "
                        "Veri kalitesi 80 altındaysa BAHİS YOK de."
                    )
                },
                {
                    "role": "user",
                    "content": analysis_prompt
                }
            ])

        except Exception as exc:
            openrouter_error = str(exc)

    if not gemini_text and not openrouter_text:
        print("İki AI motoru da başarısız.")
        return 1

    base_text = gemini_text or openrouter_text or ""

    final_text = base_text

    if gemini_text and openrouter_text:
        final_text += (
            "\n\n---\n"
            "## OpenRouter eleştirel denetimi\n\n"
            + openrouter_text
        )

    elif gemini_text:
        final_text += (
            "\n\nOpenRouter denetimi başarısız: "
            + str(openrouter_error)
        )

    else:
        final_text = (
            "# Yedek motor raporu\n\n"
            + final_text
            + "\n\nGemini başarısız: "
            + str(gemini_error)
        )

    machine = (
        extract_machine_json(gemini_text)
        or extract_machine_json(openrouter_text)
    )

    simulations = []
    skipped_simulations = 0

    if machine:
        for model_match in machine.get("matches", []):
            if not isinstance(model_match, dict):
                continue

            identifier = str(model_match.get("match_id", ""))

            source = next(
                (
                    x for x in prepared
                    if identifier in (
                        match_identifier(x["fixture"]),
                        match_slug(x["fixture"]) or ""
                    )
                ),
                None
            )

            if source is None:
                skipped_simulations += 1
                continue

            quality = source["data_quality"]

            model_match["data_quality"] = quality

            simulation = simulate_match(
                model_match,
                quality
            )

            if simulation:
                simulations.append(simulation)
            else:
                skipped_simulations += 1

    final_text += "\n\n---\n## Python simülasyon durumu\n\n"

    if simulations:
        final_text += (
            "Aşağıdaki simülasyonlar çalıştırıldı. "
            "Sonuçlar model girdilerinin doğruluğunu kanıtlamaz.\n\n"
        )

        for simulation in simulations:
            final_text += (
                "```json\n"
                + json.dumps(
                    simulation,
                    ensure_ascii=False,
                    indent=2
                )
                + "\n```\n\n"
            )
    else:
        final_text += (
            "Bu çalıştırmada güvenilir, kaynak dayanaklı model "
            "parametreleri bulunmadığından simülasyon yapılmadı. "
            "Yapılmamış simülasyonlar yapılmış gibi gösterilmedi.\n"
        )

    if skipped_simulations:
        final_text += (
            f"\nSimülasyon için uygun olmayan kayıt: "
            f"{skipped_simulations}\n"
        )

    fixture_summary = []

    for item in prepared:
        match = item["fixture"]

        fixture_summary.append({
            "sport": match.get("sport"),
            "home": match.get("home"),
            "away": match.get("away"),
            "kickoff_local": match.get("_kickoff_local"),
            "competition": match.get("competition"),
            "quality": item["data_quality"],
            "notes": item["data_notes"],
            "detail_status": item["details"].get("detail_status")
        })

    header = (
        "# QUANTITATIVE RISK ENGINE V7.1\n\n"
        f"- Çalışma: {run_id}\n"
        f"- Zaman: {now_label()}\n"
        f"- Fikstür sayısı: {len(prepared)}\n"
        f"- Simülasyon: {len(simulations)}\n"
        "- Fikstür kaynağı: SportScore\n"
        "- Saat dilimi: Europe/Istanbul\n\n"
        "## Python tarafından doğrulanan fikstür ve veri kalitesi\n\n"
        "```json\n"
        + json.dumps(
            fixture_summary,
            ensure_ascii=False,
            indent=2
        )
        + "\n```\n\n"
    )

    report = header + final_text.strip() + "\n"

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    report_path = REPORTS_DIR / (
        f"{now_local().strftime('%Y-%m-%d')}_{run_id}.md"
    )

    report_path.write_text(report, encoding="utf-8")

    prediction_count = 0

    if machine:
        prediction_count = append_predictions(
            machine.get("matches", []),
            run_id
        )

    memory["test_day"] = int(memory.get("test_day", 0)) + 1

    memory.setdefault("runs", []).append({
        "run_id": run_id,
        "status": (
            "SUCCESS_BOTH"
            if gemini_text and openrouter_text
            else "DEGRADED"
        ),
        "fixtures": len(prepared),
        "simulations": len(simulations),
        "predictions_logged": prediction_count,
        "report": str(report_path.relative_to(ROOT)),
        "gemini_error": gemini_error,
        "openrouter_error": openrouter_error
    })

    memory["runs"] = memory["runs"][-100:]
    memory["last_status"] = "SUCCESS"
    memory["last_run_utc"] = started.isoformat()

    atomic_write_json(MEMORY_FILE, memory)

    try:
        send_telegram(report)
        print("Telegram raporu gönderildi.")
    except Exception as exc:
        print("Telegram gönderim hatası:", exc)
        return 1

    print(
        f"[{now_label()}] İşlem tamamlandı. "
        f"Fikstür={len(prepared)}, "
        f"simülasyon={len(simulations)}"
    )

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(
            f"KRİTİK HATA: {type(exc).__name__}: {exc}"
        )
        sys.exit(1)
