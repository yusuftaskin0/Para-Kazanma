# Para-Kazanma

## QUANTITATIVE RISK ENGINE V8

V8, futbol ve basketbol fikstürlerini SportScore ve iddaa.com'un okunabilir etkinlik akışlarından toplar; takım geçmişi, veri kalitesi, ayrı spor modelleri ve olasılık simülasyonlarıyla analiz eder. Bahis oranı için birincil ve yetkili kaynak doğrudan iddaa.com `sportsbookv2` akışıdır. Sistem otomatik bahis yapmaz.

Gemini Google Search grounding, yaklaşan maçlar için kaynaklı güncel araştırma katmanıdır. Bu katman model olasılığı, oran, beklenen değer veya bahis kararını değiştirmez. API kotası, zaman aşımı ya da kaynak bulunamaması durumunda rapor eksik araştırmayı açıkça gösterir; kaynak doğrulanmamış maç tamamlanmış sayılmaz. Araştırma kuyruğu başarısız ilk istekte diğer maçları kalıcı olarak bekletmemek üzere çalıştırmalar arasında döner.

### Çalışma alanları

- `main`: V8 üretim dalı.
- `v8-runtime-state`: Eklemeli tahmin, sonuçlandırma, performans ve rapor kayıtları.
- `v8.*` ve `feature/*` dalları: Geliştirme ve test.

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
- Doğrudan iddaa.com futbol (`st=1`) ve basketbol (`st=2`) etkinlik akışları kullanılır.
- Yalnızca etkinlik düzeyindeki `MBS=1` kayıtları fiyat eşleştirmesine alınır. Akış ayrı market güncelleme zamanı vermediği için 15 dakikalık sınır, fiyatların V8 tarafından alındığı zamana uygulanır.
- Takım ve lig adı doğrulanmış eşleşmeli; lig farklı yazılıyorsa yalnızca canlı katalog ve aynı saat/lig adaylarıyla doğrulanmış açık alias'lar kullanılmalıdır. Başlama zamanı toleransı en fazla 5 dakikadır; belirsiz/çakışan eşleşmeler reddedilir.
- Doğrudan akış eşleşme üretmezse yalnızca taze manuel `data/iddaa_odds.json` snapshot yedek olabilir.
- Diğer bahis siteleri veya üçüncü taraf `iddaa_tr` aynaları, doğrudan iddaa.com fiyatı ve etkinlik MBS=1 doğrulamasının yerine geçemez. Harici kaynak verisi yalnızca bağımsız araştırma/karşılaştırma olarak raporlanabilir.
- `reports/iddaa_dino_parity_latest.json` bu gölge karşılaştırmanın kapsamını, karşılaştırılabilir market sayısını, birebir eşleşen/farklı fiyatları ve eşleşmeyen olayları tutar. Parite raporu kendi başına sağlayıcıyı bahis kullanımına açmaz.

### Kapsamın doğru okunması

Rapor, tüm SportScore fikstürleri içindeki fiyatlı maç oranını ve iddaa.com'un MBS=1 olarak sunduğu etkinliklerde eşleşme/fiyat oranını ayrı gösterir. Bu iki payda aynı değildir. Kaynakta listelenmeyen, fiyatı olmayan, MBS değeri 1 olmayan veya 15 dakikalık güncellik şartını geçemeyen maçlar için sistem oran üretmez. Bu nedenle dış fikstür listesinin tamamında %100 gerçek iddaa.com fiyatı garanti edilemez; amaç, iddaa.com'un gerçekten sunduğu uygun her fiyatı doğru eşleştirmek ve eksikleri görünür raporlamaktır.

### GitHub Actions

- V8 tam test workflow'u derleme ve regresyon testlerini çalıştırır.
- SportScore, iddaa.com ve Dino Markets katalog sözleşme kontrolleri sağlayıcı veri biçimlerini salt-okunur doğrular; tek başına fiyat paritesi veya MBS=1 kanıtı değildir.
- Canlı analiz, doğrudan iddaa.com MBS=1 fiyatları ile Dino iddaa_tr aynasını ayrı bir shadow audit içinde karşılaştırır. Bu denetim yalnızca rapor üretir; üçüncü taraf oranları hiçbir koşulda otomatik olarak EV veya tahmin girdisi yapmaz.
- Doğrulanmış bekleyen sonuç uzlaştırması, 90 güne kadar eski bekleyen tahminleri kapsar. SportScore ve iddaa.com her spor/çalıştırma için en fazla 14 tarih sorgular; son 7 gün her turda taranır, daha eski günler sonraki turlara döngüsel dağıtılır. Yalnızca sağlayıcıdan bitmiş durum, skor ve tam maç kimliği doğrulanan sonuçlar `v8-runtime-state` dalına eklenir.
- `QUANTITATIVE RISK ENGINE V8 daily and manual analysis`: her gün 09:00 Türkiye saati (06:00 UTC) ve manuel tetiklemeyle çalışır.

### Öğrenme ve kalibrasyon

- Performans metrikleri ve erken uyarı kontrolleri, 10 yeni ve farklı sağlayıcı-doğrulanmış tahminden sonra kaydedilir.
- Raporlar 30/50/75/100 sonuçlanmış maç kontrol noktalarını Brier, log-loss ve sınıflandırma doğruluğuyla gösterir. Bunlar bahis isabeti veya kâr garantisi değildir.
- Her model/pazar için en az 30 eski eğitim fikstürü ve 30 sonraki kronolojik holdout fikstürü olmadan kalibratör etkinleştirilmez.
- Kalibrasyon; 75/100 veri kalitesi, %70 olasılık, doğrudan iddaa.com/MBS=1, taze oran veya simülasyon kapılarını gevşetmez.

### Kritik güvenlik kuralları

1. Sağlayıcı kimliği, spor + sağlayıcı + sağlayıcı maç kimliği eşleşmeden kabul edilmez.
2. Lig, takım ve başlama zamanı eşleşmeleri doğrulanmadan oran bağlanmaz; yaklaşık/fuzzy eşleşme yapılmaz.
3. Yalnızca doğrudan iddaa.com fiyatları veya doğrulanmış manuel iddaa.com snapshot'ı EV değerlendirmesine girebilir.
4. Etkinlik MBS değeri 1 değilse veya doğrulanamıyorsa fiyat eşleştirmesi yapılmaz.
5. Tahmin ve sonuç kayıtları append-only tutulur; geçmiş satırlar değiştirilmez.
6. Eksik veri, eski fiyat veya belirsiz eşleşme tahmin edilerek tamamlanmaz.
7. Sistem iddaa.com hesabına giriş yapmaz, kupon oluşturmaz veya bahis göndermez.

Kullanım: [V8 Quick Start](docs/V8_QUICK_START.md). Teknik ayrıntılar: [iddaa oran bağlantısı](docs/IDDAA_ODDS_IMPORT.md) ve [V8 sağlayıcı entegrasyon planı](docs/V8_PROVIDER_INTEGRATION_PLAN.md).
