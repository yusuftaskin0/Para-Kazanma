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


def sanitize(text):
    out = text
    if GEMINI_API_KEY:
        out = out.replace(GEMINI_API_KEY, "***GIZLI***")
    if OPENROUTER_API_KEY:
        out = out.replace(OPENROUTER_API_KEY, "***GIZLI***")
    if TELEGRAM_BOT_TOKEN:
        out = out.replace(TELEGRAM_BOT_TOKEN, "***GIZLI***")
    return out


def load_prompt():
    f = open(PROMPT_PATH, "r", encoding="utf-8")
    content = f.read()
    f.close()
    return content


def load_memory():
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
        return "[HATA] GEMINI_API_KEY tanimli degil."
    url = "https://generativelanguage.googleapis.com/v1beta/models/" + GEMINI_MODEL + ":generateContent?key=" + GEMINI_API_KEY
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": system_prompt}
                ]
            }
        ],
        "generationConfig": {"temperature": 0.4}
    }
    try:
        resp = requests.post(url, json=payload, timeout=120)
        if resp.status_code != 200:
            body = resp.text[:500]
            return "[HATA] Gemini API " + str(resp.status_code) + ": " + sanitize(body)
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return "[HATA] Gemini cagrisi basarisiz: " + sanitize(str(e))


def call_openrouter(gemini_report, system_prompt):
    if not OPENROUTER_API_KEY:
        return "[HATA] OPENROUTER_API_KEY tanimli degil."
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": "Bearer " + OPENROUTER_API_KEY,
        "Content-Type": "application/json"
    }
    user_msg = system_prompt + "\n\n---\n\nBirinci motorun raporu asagidadir. Kendi bagimsiz analizini yap ve karsilastir.\n\n" + gemini_report
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "user", "content": user_msg}
        ],
        "temperature": 0.4
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=120)
        if resp.status_code != 200:
            body = resp.text[:500]
            return "[HATA] OpenRouter API " + str(resp.status_code) + ": " + sanitize(body)
        data = resp.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return "[HATA] OpenRouter cagrisi basarisiz: " + sanitize(str(e))


def send_telegram(text):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("[UYARI] Telegram bilgileri eksik.")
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
            print("[UYARI] Telegram gonderimi basarisiz: " + sanitize(str(e)))


def main():
    os.makedirs(REPORTS_DIR, exist_ok=True)
    now = datetime.now(TR_TZ)
    prompt = load_prompt()
    memory = load_memory()

    print("Gemini cagriliyor...")
    gemini_report = sanitize(call_gemini(prompt))

    print("OpenRouter cagriliyor...")
    second_opinion = sanitize(call_openrouter(gemini_report, prompt))

    memory["test_day"] = memory.get("test_day", 0) + 1
    memory["last_run"] = now.strftime("%Y-%m-%d %H:%M TSI")
    save_memory(memory)

    final_report = "GUNLUK ANALIZ - " + now.strftime("%Y-%m-%d %H:%M") + " TSI\n"
    final_report = final_report + "(Test Gunu: " + str(memory["test_day"]) + ")\n\n"
    final_report = final_report + "===== BIRINCI MOTOR: GEMINI =====\n\n"
    final_report = final_report + gemini_report + "\n\n"
    final_report = final_report + "===== IKINCI MOTOR: OPENROUTER =====\n\n"
    final_report = final_report + second_opinion + "\n"
    final_report = sanitize(final_report)

    report_filename = os.path.join(REPORTS_DIR, now.strftime("%Y-%m-%d") + ".md")
    f = open(report_filename, "w", encoding="utf-8")
    f.write(final_report)
    f.close()

    send_telegram(final_report)
    print("Tamamlandi. Rapor kaydedildi: " + report_filename)


if __name__ == "__main__":
    sys.exit(main())
