# Para-Kazanma

## QUANTITATIVE RISK ENGINE V8

V8, futbol ve basketbol fikstürlerini SportScore üzerinden alır; takım geçmişi, veri kalitesi, ayrı spor modelleri ve olasılık simülasyonlarıyla analiz eder. Oranları doğrudan iddaa.com'un `sportsbookv2.iddaa.com` etkinlik akışından okur. Sistem otomatik bahis yapmaz.

### Çalışma alanları

- `main`: V8 üretim dalı.
- `v8-runtime-state`: Eklemeli tahmin, sonuçlandırma, performans ve rapor kayıtları.
- `v8.0-architecture` ve takip eden geliştirme dalları: V8 geliştirme ve test.

### Yerel doğrulama

Python 3.11 önerilir.

```bash
python -m pip install -r requirements.txt
python -m compileall -q scripts tests
python -m pytest -q
```

### Temel çalışma ayarları

- Minimum veri kalitesi: `75/100`.
- Minimum model olasılığı: `70%`.
- Maç başına varsayılan simülasyon: Monte Carlo `500000`, stres testi `250000`, bootstrap `50000`.
- Doğrudan iddaa.com futbol (`st=1`) ve basketbol (`st=2`) etkinlik akışları kullanılır; üçüncü taraf oran toplayıcısı kullanılmaz.
- Yalnızca etkinlik düzeyindeki `mbc=1` kayıtları fiyat eşleştirmesine alınır. Akış ayrı market güncelleme zamanı vermediği için 15 dakikalık sınır, fiyatların V8 tarafından alındığı zamana uygulanır.
- Takım ve lig adı tam eşleşmeli; lig farklı yazılıyorsa yalnızca canlı katalog ve aynı saat/lig adaylarıyla doğrulanmış açık alias'lar kullanılmalıdır. Başlama zamanı toleransı en fazla 5 dakikadır; belirsiz/çakışan eşleşmeler reddedilir.
- Doğrudan akış eşleşme üretmezse yalnızca taze manuel `data/iddaa_odds.json` snapshot yedek olabilir.

### GitHub Actions

- V8 tam test workflow'u derleme ve regresyon testlerini çalıştırır.
- SportScore ve iddaa.com sözleşme kontrolleri sağlayıcı veri biçimlerini salt-okunur doğrular.
- Doğrulanmış bekleyen sonuç uzlaştırması, yalnızca sağlayıcıdan bitmiş durum, skor ve tam maç kimliği doğrulanan sonuçları `v8-runtime-state` dalına ekler.
- `QUANTITATIVE RISK ENGINE V8 daily and manual analysis`: her gün 09:00 Türkiye saati (06:00 UTC) ve manuel tetiklemeyle çalışır.

\n## Learning and calibration\n\n- Performance metrics and early-warning checks are checkpointed whenever a new block of 10 distinct, provider-verified settled predictions is reached. A repeated run with no new block does not duplicate the checkpoint.
- Reports also show cumulative 30/50/75/100 settled-match milestones with Brier, log-loss and classification accuracy; these are market-prediction metrics, not a qualified-bet hit rate.\n- The system tests market probability calibration using at least 30 earlier training fixtures and 30 later chronological holdout fixtures per model/market. A temperature calibrator becomes active only when holdout log-loss improves by at least 0.005.\n- Raw model probabilities are retained separately from calibrated probabilities, so future calibration training never re-trains on its own previously adjusted output.\n- Calibration does not lower the 75/100 data-quality gate, the 70% probability floor, exact iddaa.com/MBS=1 requirements, or the Monte Carlo/stress/bootstrap gates. Model architecture parameters are not automatically changed from a small sample.\n\n### Kritik güvenlik kuralları

1. Sağlayıcı kimliği, spor + sağlayıcı + sağlayıcı maç kimliği eşleşmeden kabul edilmez.
2. Lig, takım ve başlama zamanı eşleşmeleri doğrulanmadan oran bağlanmaz; yaklaşık/fuzzy eşleşme yapılmaz.
3. Yalnızca doğrudan iddaa.com fiyatları veya doğrulanmış manuel iddaa.com snapshot'ı EV değerlendirmesine girebilir.
4. Etkinlik MBS değeri 1 değilse veya doğrulanamıyorsa fiyat eşleştirmesi yapılmaz.
5. Tahmin ve sonuç kayıtları append-only tutulur; geçmiş satırlar değiştirilmez.
6. Eksik veri, eski fiyat veya belirsiz eşleşme tahmin edilerek tamamlanmaz.
7. Sistem iddaa.com hesabına giriş yapmaz, kupon oluşturmaz veya bahis göndermez.

Kullanım: [V8 Quick Start](docs/V8_QUICK_START.md). Teknik ayrıntılar: [iddaa oran bağlantısı](docs/IDDAA_ODDS_IMPORT.md) ve [V8 sağlayıcı entegrasyon planı](docs/V8_PROVIDER_INTEGRATION_PLAN.md).
