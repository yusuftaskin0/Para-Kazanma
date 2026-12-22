# Para-Kazanma

## QUANTITATIVE RISK ENGINE V8

V8, futbol ve basketbol fikstürlerini SportScore üzerinden alır; takım geçmişi, veri kalitesi, ayrı spor modelleri ve olasılık simülasyonlarıyla analiz eder. Oranları doğrudan iddaa.com'un `sportsbookv2.iddaa.com` etkinlik akışından okur. Sistem otomatik bahis yapmaz.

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
- Doğrudan iddaa.com futbol (`st=1`) ve basketbol (`st=2`) etkinlik akışları kullanılır; üçüncü taraf oran toplayıcısı kullanılmaz.
- Yalnızca etkinlik düzeyindeki `mbc=1` kayıtları fiyat eşleştirmesine alınır. Akış ayrı market güncelleme zamanı vermediği için 15 dakikalık sınır, fiyatların V8 tarafından alındığı zamana uygulanır.
- Takım ve lig adı tam eşleşmeli; lig farklı yazılıyorsa yalnızca canlı katalog ve aynı saat/lig adaylarıyla doğrulanmış açık `IDDAA_COM_LEAGUE_MAP_JSON` ve `IDDAA_COM_TEAM_MAP_JSON` alias'ları kullanılmalıdır. Başlama zamanı toleransı en fazla 5 dakikadır; belirsiz/çakışan eşleşmeler reddedilir.
- Doğrudan akış eşleşme üretmezse yalnızca taze manuel `data/iddaa_odds.json` snapshot yedek olabilir.

### GitHub Actions

- `QUANTITATIVE RISK ENGINE V8 full test suite`: V8 dalına push ve PR kontrolleri; derleme ve testler.
- `SportScore provider contract probe`: sağlayıcı fikstür/kimlik sözleşmesini salt-okunur doğrular.
- `iddaa.com direct sportsbook contract probe`: futbol ve basketbol akışları, lig kataloğu ve market kodlarını salt-okunur doğrular.
- `V8 verified pending settlement reconciliation`: altı saatte bir geçmiş başlama zamanlı tahminleri kontrol eder; yalnızca sağlayıcıdan bitmiş durum, skor ve tam maç kimliği doğrulanan sonuçları `v8-runtime-state` dalına ekler. Tahmin kayıtlarını değiştirmez.
- `QUANTITATIVE RISK ENGINE V8 daily and manual analysis`: her gün 09:00 Türkiye saati (06:00 UTC) ve manuel tetiklemeyle çalışır. Programlı çalışma GitHub'ın varsayılan dal kuralı nedeniyle V8 PR'ı `main` dalına alındıktan sonra etkinleşir. Yeni tahminler, simülasyonlar, rapor ve Telegram bildirimi üretir.

### Kritik güvenlik kuralları

1. Sağlayıcı kimliği, spor + sağlayıcı + sağlayıcı maç kimliği eşleşmeden kabul edilmez.
2. Lig, takım ve başlama zamanı eşleşmeleri doğrulanmadan oran bağlanmaz; yaklaşık/fuzzy eşleşme yapılmaz.
3. Yalnızca doğrudan iddaa.com fiyatları veya doğrulanmış manuel iddaa.com snapshot'ı EV değerlendirmesine girebilir.
4. Etkinlik MBS değeri 1 değilse veya doğrulanamıyorsa fiyat eşleştirmesi yapılmaz.
5. Tahmin ve sonuç kayıtları append-only tutulur; geçmiş satırlar değiştirilmez.
6. Eksik veri, eski fiyat veya belirsiz eşleşme tahmin edilerek tamamlanmaz.
7. Sistem iddaa.com hesabına giriş yapmaz, kupon oluşturmaz veya bahis göndermez.

Kullanım: [V8 Quick Start](docs/V8_QUICK_START.md). Teknik ayrıntılar: [iddaa oran bağlantısı](docs/IDDAA_ODDS_IMPORT.md) ve [V8 sağlayıcı entegrasyon planı](docs/V8_PROVIDER_INTEGRATION_PLAN.md).
