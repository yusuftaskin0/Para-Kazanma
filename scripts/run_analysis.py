
"""
GUNLUK BAHIS ANALIZI OTOMASYONU
Gemini + OpenRouter + Telegram + Gunluk Rapor + Hafiza
"""

import json
import os
import sys
from datetime import datetime, timezone, timedelta

import requests


# ==================================================
# 1. DOSYA YOLLARI
# ==================================================

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROMPT_PATH = os.path.join(ROOT, "scripts", "prompt.md")
MEMORY_PATH = os.path.join(ROOT, "memory.json")
REPORTS_DIR = os.path.join(ROOT, "reports")


# ==================================================
# 2. ZAMAN DILIMI
# ==================================================

TR_TZ = timezone(timedelta(hours=3))


# ==================================================
# 3. API ANAHTARLARI
# ==================================================

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()


# ==================================================
# 4. AI MODELLERI
# ==================================================

GEMINI_MODEL = "gemini-3.8-flash"
OPENROUTER_MODEL = "deepseek/deepseek-chat:free"


# ==================================================
# 5. PROMPT DOSYASINI OKU
# ==================================================

def load_prompt():

    if not os.path.exists(PROMPT_PATH):
        raise FileNotFoundError(
            "Prompt dosyasi bulunamadi: " + PROMPT_PATH
        )

    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    if not content.strip():
        raise ValueError("prompt.md dosyasi bos.")

    return content


# ==================================================
# 6. HAFIZA SISTEMI
# ==================================================

def load_memory():

    if not os.path.exists(MEMORY_PATH):
        return {
            "test_day": 0,
            "last_run": None
        }

    try:
        with open(MEMORY_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            raise ValueError("Hafiza dosyasi sozluk formatinda degil.")

        return data

    except (json.JSONDecodeError, ValueError) as e:

        print("MEMORY ERROR:", str(e))

        return {
            "test_day": 0,
            "last_run": None
        }


def save_memory(memory):

    with open(MEMORY_PATH, "w", encoding="utf-8") as f:
        json.dump(
            memory,
            f,
            ensure_ascii=False,
            indent=2
        )


# ==================================================
# 7. GEMINI ANALIZ MOTORU
# ==================================================

def call_gemini(system_prompt):

    if not GEMINI_API_KEY:
        return None, "GEMINI_API_KEY tanimli degil"

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        + GEMINI_MODEL
        + ":generateContent"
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
                        "text": system_prompt
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.4
        }
    }

    try:

        resp = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=180
        )

        print("GEMINI STATUS:", resp.status_code)

        if resp.status_code != 200:

            print("GEMINI ERROR:", resp.text[:1500])

            return None, (
                "Gemini API hata kodu "
                + str(resp.status_code)
            )

        data = resp.json()

        candidates = data.get("candidates", [])

        if not candidates:

            print("GEMINI RESPONSE:", str(data)[:1500])

            return None, "Gemini bos cevap dondurdu"

        parts = (
            candidates[0]
            .get("content", {})
            .get("parts", [])
        )

        text_parts = [
            part.get("text", "")
            for part in parts
            if isinstance(part.get("text"), str)
        ]

        result = "\n".join(text_parts).strip()

        if not result:
            return None, "Gemini cevap icerigi bos"

        print("GEMINI: Basarili cevap alindi.")

        return result, None

    except requests.Timeout:

        print("GEMINI: Zaman asimi.")

        return None, "Gemini zaman asimi"

    except requests.RequestException as e:

        print("GEMINI CONNECTION ERROR:", str(e))

        return None, "Gemini baglanti hatasi"

    except (ValueError, KeyError, IndexError, TypeError) as e:

        print("GEMINI RESPONSE ERROR:", str(e))

        return None, "Gemini cevap formati hatali"


# ==================================================
# 8. OPENROUTER ANALIZ MOTORU
# ==================================================

def call_openrouter(gemini_report, system_prompt):

    if not OPENROUTER_API_KEY:
        return None, "OPENROUTER_API_KEY tanimli degil"

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": "Bearer " + OPENROUTER_API_KEY,
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/yusuftaskin0/Para-Kazanma",
        "X-OpenRouter-Title": "Para-Kazanma"
    }

    user_msg = (
        "Asagida Gemini adli birinci analiz motorunun raporu bulunuyor.\n\n"

        "Bu raporu dogrudan dogru kabul etme. "
        "Kendi degerlendirmelerini yap ve mumkun oldugunca "
        "bagimsiz analiz gerceklestir.\n\n"

        "Istatistiksel verileri, tahminleri, olasiliklari ve "
        "sonuclari elestirel sekilde incele.\n\n"

        "Gemini raporundaki hatalari, tutarsizliklari, eksik "
        "bilgileri ve asiri iyimser tahminleri belirt.\n\n"

        "Iki analiz arasinda farklilik varsa bu farkliligi "
        "acikca acikla.\n\n"

        "Eksik verileri uydurma. Gerceklestirmedigin "
        "hesaplamalari yapilmis gibi gosterme. "
        "Kaynaklarini dogrulayamadigin bilgileri kesin veri "
        "olarak sunma.\n\n"

        "Kesin kazanc veya garanti iddiasinda bulunma. "
        "Guvenilir bir firsat yoksa bahis onermeme secenegini kullan.\n\n"

        "GEMINI RAPORU:\n\n"
        + str(gemini_report)
    )

    payload = {
        "model": OPENROUTER_MODEL,

        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_msg
            }
        ],

        "temperature": 0.4,
        "max_tokens": 8000
    }

    try:

        resp = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=180
        )

        print("OPENROUTER STATUS:", resp.status_code)

        if resp.status_code != 200:

            print("OPENROUTER ERROR:", resp.text[:1500])

            return None, (
                "OpenRouter API hata kodu "
                + str(resp.status_code)
            )

        data = resp.json()

        choices = data.get("choices", [])

        if not choices:

            print("OPENROUTER RESPONSE:", str(data)[:1500])

            return None, "OpenRouter bos cevap dondurdu"

        message = choices[0].get("message", {})
        content = message.get("content")

        if not isinstance(content, str) or not content.strip():

            return None, "OpenRouter cevap icerigi bos veya gecersiz"

        print("OPENROUTER: Basarili cevap alindi.")

        return content.strip(), None

    except requests.Timeout:

        print("OPENROUTER: Zaman asimi.")

        return None, "OpenRouter zaman asimi"

    except requests.RequestException as e:

        print("OPENROUTER CONNECTION ERROR:", str(e))

        return None, "OpenRouter baglanti hatasi"

    except (ValueError, KeyError, IndexError, TypeError) as e:

        print("OPENROUTER RESPONSE ERROR:", str(e))

        return None, "OpenRouter cevap formati hatali"


# ==================================================
# 9. TELEGRAM BILDIRIM SISTEMI
# ==================================================

def send_telegram(message):

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:

        print("Telegram bilgileri eksik.")

        return False

    url = (
        "https://api.telegram.org/bot"
        + TELEGRAM_BOT_TOKEN
        + "/sendMessage"
    )

    # Telegram mesaj uzunlugu icin parcalama.
    chunk_size = 3500

    chunks = [
        message[i:i + chunk_size]
        for i in range(0, len(message), chunk_size)
    ]

    if not chunks:
        chunks = ["Bos rapor."]

    all_sent = True

    for index, chunk in enumerate(chunks, start=1):

        try:

            response = requests.post(
                url,
                json={
                    "chat_id": TELEGRAM_CHAT_ID,
                    "text": chunk
                },
                timeout=30
            )

            if response.status_code != 200:

                print(
                    "TELEGRAM API ERROR:",
                    response.status_code,
                    response.text[:1000]
                )

                all_sent = False

                continue

            result = response.json()

            if not result.get("ok", False):

                print(
                    "TELEGRAM ERROR:",
                    str(result)[:1000]
                )

                all_sent = False

                continue

            print(
                "TELEGRAM: Mesaj gonderildi "
                + str(index)
                + "/"
                + str(len(chunks))
            )

        except requests.RequestException as e:

            print("TELEGRAM CONNECTION ERROR:", str(e))

            all_sent = False

    if all_sent:
        print("TELEGRAM: Butun mesajlar basariyla gonderildi.")

    else:
        print("TELEGRAM: Bazi mesajlar gonderilemedi.")

    return all_sent


# ==================================================
# 10. ANA OTOMASYON
# ==================================================

def main():

    print("=" * 50)
    print("GUNLUK BAHIS ANALIZI OTOMASYONU BASLADI")
    print("=" * 50)

    os.makedirs(REPORTS_DIR, exist_ok=True)

    now = datetime.now(TR_TZ)

    print("CALISMA ZAMANI:", now.strftime("%Y-%m-%d %H:%M:%S"))

    # Prompt ve hafiza dosyalarini oku.
    prompt = load_prompt()

    memory = load_memory()

    # Birinci motor: Gemini.
    print("\nGEMINI ANALIZI BASLIYOR...")

    gemini_text, gemini_err = call_gemini(prompt)

    if gemini_err:

        gemini_section = (
            "[HATA] "
            + gemini_err
            + " (Detay icin GitHub Actions logunu kontrol et.)"
        )

    else:

        gemini_section = gemini_text

    # Ikinci motor: OpenRouter.
    print("\nOPENROUTER ANALIZI BASLIYOR...")

    second_text, second_err = call_openrouter(
        gemini_section,
        prompt
    )

    if second_err:

        second_section = (
            "[HATA] "
            + second_err
            + " (Detay icin GitHub Actions logunu kontrol et.)"
        )

    else:

        second_section = second_text

    # Hafiza kaydi.
    memory["test_day"] = memory.get("test_day", 0) + 1

    memory["last_run"] = now.strftime("%Y-%m-%d %H:%M TSI")

    save_memory(memory)

    # Nihai raporu olustur.
    final_report = (
        "GUNLUK ANALIZ - "
        + now.strftime("%Y-%m-%d %H:%M")
        + " TSI\n"
    )

    final_report += (
        "(Test Gunu: "
        + str(memory["test_day"])
        + ")\n\n"
    )

    final_report += (
        "===== BIRINCI MOTOR: GEMINI =====\n\n"
        + gemini_section
        + "\n\n"
    )

    final_report += (
        "===== IKINCI MOTOR: OPENROUTER =====\n\n"
        + second_section
        + "\n"
    )

    # Gunluk Markdown raporunu kaydet.
    report_filename = os.path.join(
        REPORTS_DIR,
        now.strftime("%Y-%m-%d") + ".md"
    )

    with open(report_filename, "w", encoding="utf-8") as f:
        f.write(final_report)

    print("\nRAPOR KAYDEDILDI:", report_filename)

    # Telegram bildirimi.
    print("\nTELEGRAM BILDIRIMI GONDERILIYOR...")

    send_telegram(final_report)

    print("\n" + "=" * 50)
    print("GUNLUK ANALIZ OTOMASYONU TAMAMLANDI")
    print("=" * 50)

    return 0


# ==================================================
# 11. PROGRAM GIRIS NOKTASI
# ==================================================

if __name__ == "__main__":

    try:

        sys.exit(main())

    except Exception as e:

        print("KRITIK OTOMASYON HATASI:", repr(e))

        sys.exit(1)
