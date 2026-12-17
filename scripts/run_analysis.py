"""
GÜNLÜK BAHİS ANALİZİ OTOMASYONU
--------------------------------
Bu script:
  1. prompt.md içindeki sistem talimatını okur
  2. Gemini API'ye (birinci motor) gönderir, raporu alır
  3. Gemini raporunu OpenRouter üzerinden ücretsiz bir modele (ikinci motor,
     bağımsız doğrulama) gönderir
  4. İki çıktıyı birleştirip tek bir Türkçe rapor üretir
  5. memory.json'u günceller (test günü sayacı)
  6. Raporu Telegram'a gönderir ve reports/ klasörüne kaydeder

Gerekli ortam değişkenleri (GitHub Actions secrets olarak eklenecek):
  GEMINI_API_KEY
  OPENROUTER_API_KEY
  TELEGRAM_BOT_TOKEN
  TELEGRAM_CHAT_ID
"""

import json
import os
import sys
from datetime import datetime, timezone, timedelta

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPT_PATH = os.path.join(ROOT, "scripts", "prompt.md")
MEMORY_PATH = os.path.join(ROOT, "memory.json")
REPORTS_DIR = os.path.join(ROOT, "reports")

TR_TZ = timezone(timedelta(hours=3))

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

GEMINI_MODEL = "gemini-2.0-flash"
OPENROUTER_MODEL = "deepseek/deepseek-r1:free"


def load_prompt() -> str:
    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()


def load_memory() -> dict:
    if not os.path.exists(MEMORY_PATH):
        return {
            "test_start_date": datetime.now(TR_TZ).strftime("%Y-%m-%d"),
            "test_day": 0,
            "total_predictions": 0,
            "wins": 0,
            "losses": 0,
            "void": 0,
            "last_run": None,
        }
    with open(MEMORY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_memory(memory: dict) -> None:
    with open(MEMORY_PATH, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)


def call_gemini(system_prompt: str) -> str:
    if not GEMINI_API_KEY:
        return "[HATA] GEMINI_API_KEY tanımlı değil."
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "contents": [{"role": "user", "parts": [{"text": system_prompt}]}],
        "generationConfig": {"temperature": 0.4},
    }
    try:
        resp = requests.post(url, json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:  # noqa: BLE001
        return f"[HATA] Gemini çağrısı başarısız: {e}"


def call_openrouter(gemini_report: str, system_prompt: str) -> str:
    if not OPENROUTER_API_KEY:
        return "[HATA] OPENROUTER_API_KEY tanımlı değil."
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    user_msg = (
        system_prompt
        + "\n\n---\n\nBirinci motorun (Gemini) ürettiği rapor aşağıdadır. "
        "Bunu GÖRMEDEN ÖNCE kendi bağımsız araştırmanı yapmış gibi davran; "
        "ardından kendi bağımsız tahminlerini üret ve birinci motorla "
        "karşılaştır. 5 puandan büyük olasılık farklarını ayrıca belirt.\n\n"
        f"BİRİNCİ MOTOR RAPORU:\n{gemini_report}"
    )
    payload = {
        "model": OPENROUTER
