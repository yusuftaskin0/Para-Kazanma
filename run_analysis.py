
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
        "Aşağıda Gemini adlı birinci analiz motorunun raporu bulunuyor.\n\n"
        "Bu raporu doğru kabul ederek tekrar etme. Kendi analizini "
        "bağımsız şekilde gerçekleştir. Verilerdeki hataları, "
        "tutarsızlıkları, eksikleri ve aşırı iyimser tahminleri sorgula.\n\n"
        "İki analiz arasında farklılık varsa bunu açıkça belirt. "
        "Eksik verileri uydurma. Gerçekleştirmediğin hesaplamaları "
        "yapılmış gibi gösterme. Kesin kazanç veya garanti iddiasında "
        "bulunma. Güvenilir bir fırsat yoksa bahis önermeme seçeneğini "
        "kullan.\n\n"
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
            print("OPENROUTER ERROR:", resp.text[:1000])
            return None, (
                "OpenRouter API hata kodu "
                + str(resp.status_code)
            )

        data = resp.json()
        choices = data.get("choices", [])

        if not choices:
            print("OPENROUTER RESPONSE:", str(data)[:1000])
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
