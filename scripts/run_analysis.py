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

GEMINI_MODEL = "gemini-3.8-flash"
OPENROUTER_MODEL = "deepseek/deepseek-chat:free"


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
    user_msg = system_prompt + "\n\n---\n\nBirinci motorun raporu asagidadir. Kendi bagimsiz analizini yap.\n\n" + gemini_report
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": user_msg}],
        "temperature": 0.4
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=120)
        print("OPENROUTER STATUS: " + str(resp.status_code))
        print("OPENROUTER BODY: " + resp.text[:2000])
        if resp.status_code != 200:
            return None, "OpenRouter API hata kodu " + str(resp.status_code)
        data = resp.json()
        return data["choices"][0]["message"]["content"], None
    except Exception as e:
        print("OPENROUTER EXCEPTION: " + repr(e))
        return None, "OpenRouter baglanti hatasi"


def send_telegram(text):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram bilgileri eksik.")
        return
    url = "https://api.telegram.org/bot" + TELEGRAM_BOT_TOKEN + "/sendMessage"
    chunks = []
    i = 0
    while i < len(text):
        chunks.append(text[i:i+3500])
        i = i + 3500
    if len(chunks) == 0:
        chunks = [text]
    for chunk in chunks:
        try:
            requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": chunk}, timeout=30)
        except Exception as e:
            print("Telegram gonderim hatasi: " + repr(e))


def main():
    os.makedirs(REPORTS_DIR, exist_ok=True)
    now = datetime.now(TR_TZ)
    prompt = load_prompt()
    memory = load_memory()

    gemini_text, gemini_err = call_gemini(prompt)
    if gemini_err:
        gemini_section = "[HATA] " + gemini_err + " (detay icin Actions logunu kontrol et)"
    else:
        gemini_section = gemini_text

    second_text, second_err = call_openrouter(gemini_section, prompt)
    if second_err:
        second_section = "[HATA] " + second_err + " (detay icin Actions logunu kontrol et)"
    else:
        second_section = second_text

    memory["test_day"] = memory.get("test_day", 0) + 1
    memory["last_run"] = now.strftime("%Y-%m-%d %H:%M TSI")
    save_memory(memory)

    final_report = "GUNLUK ANALIZ - " + now.strftime("%Y-%m-%d %H:%M") + " TSI\n"
    final_report = final_report + "(Test Gunu: " + str(memory["test_day"]) + ")\n\n"
    final_report = final_report + "===== BIRINCI MOTOR: GEMINI =====\n\n"
    final_report = final_report + gemini_section + "\n\n"
    final_report = final_report + "===== IKINCI MOTOR: OPENROUTER =====\n\n"
    final_report = final_report + second_section + "\n"

    report_filename = os.path.join(REPORTS_DIR, now.strftime("%Y-%m-%d") + ".md")
    f = open(report_filename, "w", encoding="utf-8")
    f.write(final_report)
    f.close()

    send_telegram(final_report)
    print("Tamamlandi.")


if __name__ == "__main__":
    sys.exit(main())
