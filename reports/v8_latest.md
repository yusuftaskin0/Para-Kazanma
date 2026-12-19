# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-19T20:41:26.571643+00:00
- Futbol fikstürü: 649
- Basketbol fikstürü: 225
- Analize uygun maç: 863
- Kalite nedeniyle engellenen: 6
- Analiz hatası: 5
- Yeni kaydedilen pre-match tahmin: 3
- Zaten kayıtlı olduğu için atlanan: 860
- Simülasyon toplamları: Monte Carlo=431500000, Stres testi=215750000, Bootstrap=43150000
- Sonuçlandırılan tahmin: 0

## Veri kaynağı / sonuç doğrulama uyarıları
- Veri kaynağı uyarısı yok.

## Performans değerlendirmesi
- Sonuçlandırılmış tahmin sayısı: 0
- Pazar gözlemi: 0
- Brier: None
- Log-loss: None
- Eşik 0.5 sınıflandırma doğruluğu: None
- 10 tahminlik erken uyarı penceresi hazır: False

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

## İnceleme ve Eleştirel Değerlendirme Raporu

Sunulan miktarsal risk motoru raporu, futbol ve basketbol branşlarında geniş bir maç havuzu (toplam 874 işlenen fikstür arasından 863 analize uygun maç) için olasılıksal çıktılar üretmiştir. Raporun metodolojik tutarlılığı, sınırlamaları ve sayısal verilerin durumu aşağıda tarafsız bir şekilde incelenmiştir.

### 1. Veri Kalitesi ve Kapsamı
* **Veri Kalitesi Skorları:** İncelenen maçların büyük çoğunluğunda veri kalitesi 95/100 seviyesindedir. Ancak bazı karşılaşmalarda (örneğin *TTHL TDTT Gia Lai U19 - HVBD Nutifood U19* 67/100, *Halaba Ketema - Gamo Chencha* 71/100 gibi) veri kalitesinin düşük olduğu ve sistem tarafından **"VERİ KALİTESİ YETERSİZ"** olarak işaretlendiği görülmektedir. Bu tür maçların kararlarında model belirsizliği daha yüksektir.
* **Analiz Hataları:** *Chongqing U18 - Guangdong U18*, *Van Xuan Dan Phuong U19 - PVF-CAND U19* ve *Naivas FC - Spitfire* gibi bazı eşleşmelerde geçmiş maç verilerinin yetersizliği (*DataValidationError*) nedeniyle analiz hatası alınmış ve sistem süreci durdurmuştur. Bu durum, veri tabanı eksikliklerinin motor tarafından doğru şekilde yakalandığını göstermektedir.

### 2. İstatistiksel Model ve Varsayımlar (Şeffaflık)
Rapor, kullanılan matematiksel modelin sınırlarını açıkça belirtmektedir. Model uyarılarında yer alan hususlar şunlardır:
* **Gol Oranları:** Takımların attığı gol ve rakibin yediği gol ortalamalarının eşit ağırlıklı birleşimiyle sınırlıdır.
* **Eksik Düzeltmeler:** Temel sürüm olmasından ötürü lig ortalaması, xG (beklenen gol), kadro/sakatlık raporları ve rakip gücü düzeltmeleri hesaplamalara dahil edilmemiştir.
* **Dağılım Sınırları:** Poisson varsayımı ve 12 gol dağılım sınırı kullanılması, uç skor senaryolarında model belirsizliği doğurmaktadır.
* **Basketbol Modeli:** Skor tahminlerinde standart sapmanın eksik olması durumunda %10/8'lik temkinli sayı tabanı varsayılmıştır; normal dağılım yaklaşımı sabit 2.5 sayı saha avantajı baz almaktadır.

### 3. İstatistiksel Kanıt vs. Yapay Zeka / Finansal Söylem Ayrımı
* **Oran Eksikliği:** Raporun başında ve genelinde belirtildiği üzere, müsabakalar için **oran (bahis oranı/odds) sağlanmamıştır**. Bu nedenle Beklenen Değer (EV) hesaplamaları yapılmamıştır.
* **Kâr Garantisi Olmaması:** Sistem veya rapor hiçbir noktada bahis kârlılığı vadetmemektedir. Olasılık değerleri (örneğin futbol maçlarındaki `home_win`, `away_win` veya basketbol alt/üst yüzdeleri) yalnızca geçmiş verilerin matematiksel dağılımını yansıtır; kesin sonuç veya kazanç garantisi **kesinlikle değildir**.
* **Yapay Zeka Durumu:** Raporun alt bölümünde Gemini ve Openrouter gibi AI sağlayıcılarının durumunun `NOT_RUN` olduğu, yani bu rapordaki sayısal çıktıların tamamen Python tabanlı miktarsal motor hesaplamalarına dayandığı ve AI yorumlarıyla manipüle edilmediği görülmektedir.

### 4. Performans Metrikleri
* Rapor tarihindeki performans değerlendirme bölümünde henüz sonuçlandırılmış tahmin bulunmadığı (`Sonuçlandırılmış tahmin sayısı: 0`), Brier ve Log-loss gibi doğruluk metriklerinin `None` olduğu belirtilmiştir. Bu, motorun henüz geçmiş tahminleri sonuçlarla eşleyerek bir doğruluk skoru üretemediğini gösterir.

---
*Bu değerlendirme, raporda yer alan sayısal değerleri değiştirmeden, yalnızca sistemin sunduğu teknik kısıtları ve model varsayımlarını ortaya koymak amacıyla hazırlanmıştır.*
### Openrouter
- Durum: SUCCEEDED

**Secondary Reviewer Assessment — Quantitative Risk Engine V8.0 Report**

### 1. What the report actually contains (numerical truth per the Python output)
- **Fixtures processed:** 649 football + 225 basketball = 874 total fixture blocks.
- **Analyzable matches:** 863.
- **Blocked / excluded:** 6 matches for insufficient data quality (“VERİ KALİTESİ YETERSİZ”); 5 matches for analysis errors (“ANALİZ HATASI”, e.g., missing ≥3 valid home/away history matches).
- **Prediction status:** 3 newly recorded pre-match predictions; 860 skipped because the prediction was already recorded (“TAHMİN ZATEN KAYITLI” / “TAHMİN KAYDEDİLDİ”).
- **Concluded predictions:** 0.
- **Simulation totals (internal engine counts only):** Monte Carlo 431,500,000; stress test 215,750,000; bootstrap 43,150,000. These are engine run counts, not empirical validation results.
- **Performance metrics:** Brier = None; Log-loss = None; threshold-0.5 classification accuracy = None; early-warning window not ready.

### 2. Critical limitations stated in the report itself
- **No odds → no EV:** The header states “Oran verilmediği için EV hesaplanmadı” (Expected Value not calculated because odds were not provided). Therefore no probability can be converted into a betting edge or expected profit.
- **Football model:** Goal probabilities are an equal-weighted blend of each team’s scored and conceded averages. The report explicitly says league average, xG, squad/injuries, and opponent-strength adjustments are **absent** in this basic version. It also flags a Poisson assumption and a 12-goal distribution cap as sources of model uncertainty.
- **Basketball model:** Score probabilities use team scoring and opponent-conceded averages with equal weighting. If standard deviation is missing, a cautious default of 10/8 is used. It assumes a normal distribution, a fixed 2.5-point home advantage, and at least a 6-point standard-deviation base. Overtime, tempo, roster, injuries, and league adjustments are **absent**.
- **Data quality:** Most entries are 95/100, but several are materially lower (e.g., 67, 71, 77, 80, 85, 86, 87, 89, 92). Low-quality entries are flagged, but the underlying probabilities for those matches still appear in the output with the same model assumptions.

### 3. Validation gap
Because **zero predictions have been concluded**, there are no realized outcomes to compare against the published probabilities. Consequently:
- No Brier score, log-loss, or accuracy can be computed.
- No backtesting or calibration curve is available in this report.
- The simulation counts (Monte Carlo, stress test, bootstrap) are internal engine iterations, not out-of-sample empirical validation.

### 4. AI commentary status
- Gemini: `NOT_RUN`
- Openrouter: `NOT_RUN`
- The report itself states: “AI yorumları Python hesaplamalarının yerine geçmez; iki sağlayıcının aynı görüşte olması bağımsız doğrulama değildir.” (AI comments do not replace Python calculations; agreement between two providers is not independent validation.)

**I do not treat the Gemini commentary as independent statistical validation.** It is a narrative layer over the same Python output and adds no numerical evidence.

### 5. Data-integrity observation (from the supplied text)
The supplied report text contains repeated blocks for at least some fixtures (e.g., `Ethiopia Nigd Bank - Hadiya Hossana`, `Al Shorta - Al Quwa Al Jawiya`, `Al-Kahraba Club - Mosul FC`, `Al-Mina'a SC - Al Jolan SC`, `Al Talaba - Erbil SC`, `Al Zawraa SC - Al Karma`, `Ghaz Al Shamal - Al-Naft SC`, `Karbala'a - Diyala`, `Naft Missan - Al Gharraf`, `Newroz SC - Al Karkh`, `Zakho SC - Duhok SC` appear more than once with identical probabilities). This suggests duplication in the source text or export; I have not attempted to deduplicate or recalculate anything.

### 6. Bottom-line uncertainty statement
All probabilities in the report (e.g., `home_win`, `away_win`, `btts_yes`, over/under goal or point totals) are **model outputs from a basic version of the engine**, not observed frequencies, not odds-implied probabilities, and not guarantees of outcome. The absence of odds means no expected value can be assessed. The absence of concluded predictions means no accuracy or calibration metric exists. Low data-quality matches and missing structural adjustments (xG, injuries, tempo, etc.) further increase uncertainty.

**Use of these numbers for wagering or decision-making should account for: unquantified model error, missing EV, no backtesting, variable input-data quality, and possible fixture duplication in the source report.**

> AI yorumları Python hesaplamalarının yerine geçmez; iki sağlayıcının aynı görüşte olması bağımsız doğrulama değildir.
> Misli oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
