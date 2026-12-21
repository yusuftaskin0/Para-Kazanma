# Para-Kazanma

## QUANTITATIVE RISK ENGINE V8

V8, futbol ve basketbol fikstürlerini SportScore üzerinden alır; takım geçmişi, veri kalitesi, ayrı spor modelleri ve olasılık simülasyonlarıyla analiz eder. Dino Markets üzerinden yalnızca `iddaa_tr` fiyatları okunabilir. Sistem otomatik bahis yapmaz.

### Çalışma alanları

- `v8.0-architecture`: V8 geliştirme ve test dalı.
- `v8-runtime-state`: Eklemeli tahmin, sonuçlandırma, performans ve rapor kayıtları.
- `main`: üretim dalı; V8 ayrıca gözden geçirilip onaylanmadan değiştirilmez.

### Yerel doğrulama

Python 3.11 önerilir.

```bash
python -m pip install -r requirements.txt
python -m compileall -q scripts tests
python -m pytest -q
```

### Temel çalışma ayarları

- Minimum veri kalitesi: `80/100`; yapılandırma, kalite değerlendirmesi ve kayıt katmanlarında alt sınır olarak zorlanır.
- Minimum model olasılığı: `70%`.
- Maç başına varsayılan simülasyon: Monte Carlo `500000`, stres testi `250000`, bootstrap `50000`.
- Dino fiyat bütçesi: çalıştırma başına en fazla 60 etkinlik ve 20 lig sorgusu.
- Dino market ve `as_of` yanıt tazeliği: en fazla 15 dakika.
- Manuel `iddaa.com` snapshot tazeliği: en fazla 15 dakika.
- Dino `iddaa_tr` fiyatlarının iddaa.com ekranıyla birebir paritesi doğrulanana kadar EV/value kapalıdır.

### GitHub Actions

- `QUANTITATIVE RISK ENGINE V8 full test suite`: V8 dalına push ve PR kontrolleri; derleme, testler ve push sırasında sıfır fiyat-kredili Dino katalog denetimi.
- `QUANTITATIVE RISK ENGINE V8 manual analysis`: yalnızca manuel başlatılır. Tahmin/sonuç verisini `v8-runtime-state` dalına ekleyebilir ve Telegram bildirimi gönderebilir.
- Canlı fiyat istekleri sağlayıcı kredisi tüketebilir. Eski, kullanılamayan veya kimliği kesin eşleşmeyen fiyatlar reddedilir.

### Kritik güvenlik kuralları

1. Sağlayıcı kimliği, spor + sağlayıcı + sağlayıcı maç kimliği eşleşmeden kabul edilmez.
2. Lig, takım ve başlama zamanı eşleşmeleri doğrulanmadan oran bağlanmaz; yaklaşık/fuzzy eşleşme yapılmaz.
3. Oran kaynağı ve fiyat paritesi ayrı saklanır; doğrulanmamış Dino kaynağı EV üretmez.
4. Tahmin ve sonuç kayıtları append-only tutulur; geçmiş satırlar değiştirilmez.
5. Eksik veri, eski fiyat veya belirsiz eşleşme tahmin edilerek tamamlanmaz.
6. Sistem iddaa.com hesabına giriş yapmaz, kupon oluşturmaz veya bahis göndermez.

Ayrıntılar: [iddaa oran bağlantısı](docs/IDDAA_ODDS_IMPORT.md) ve [V8 sağlayıcı entegrasyon planı](docs/V8_PROVIDER_INTEGRATION_PLAN.md).
