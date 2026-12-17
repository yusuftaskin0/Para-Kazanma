"""
GUNLUK BAHIS ANALIZI OTOMASYONU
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

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

GEMINI_MODEL = "gemini-2.0-flash"
OPENROUTER_MODEL = "deepseek/deepseek-r1:free"


def load_prompt():
    f = open(PROMPT_PATH, "r", encoding="utf-8")
    content = f.read()
    f.close()
    return content


def load_memory():
    if not os.path.exists(MEMORY_PATH):
        return {
            "test_day": 0,
            "last_run": None,
        }
    f = open(MEMORY_PATH, "r", encoding="utf-8")
    data = json.load(f)
    f.close()
    return data


def save_memory(memory):
    f = open(MEMORY_PATH, "w", encoding="utf-8")
    json.dump(memory, f, ensure_ascii=False, indent=2)
    f.close()


def call_gemini(system_prompt):
    if not GEMINI_API_KEY:
        return None, "GEMINI_API_KEY tanimli degil"
    url = "https://generativelanguage.googleapis.com/v1beta/models/" + GEMINI_MODEL + ":generateContent"
    headers = {"x-goog-api-key": GEMINI_API_KEY, "Content-Type": "application/json"}
    payload = {
        "contents": [{"role": "user", "parts": [{"text": system_prompt}]}],
        "generationConfig": {"temperature": 0.4}
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=120)
        print("GEMINI STATUS: " + str(resp.status_code))
        print("GEMINI BODY: " + resp.text[:2000])
        if resp.status_code != 200:
            return None, "Gemini API hata kodu " + str(resp.status_code)
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"], None
    except Exception as e:
        print("GEMINI EXCEPTION: " + repr(e))
        return None, "Gemini baglanti hatasi"


def call_openrouter(gemini_report, system_prompt):
    if not OPENROUTER_API_KEY:
        return None, "OPENROUTER_API_KEY tanimli degil"
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": "Bearer " + OPENROUTER_API_KEY,
        "Content-Type": "application/json"
    }
    user_msg = system_prompt + "\n
