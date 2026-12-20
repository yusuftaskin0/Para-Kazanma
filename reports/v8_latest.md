# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-19T23:20:07.683700+00:00
- Futbol fikstürü: 649
- Basketbol fikstürü: 218
- Analize uygun maç: 824
- Kalite nedeniyle engellenen: 4
- Analiz hatası: 7
- Yeni kaydedilen pre-match tahmin: 0
- Zaten kayıtlı olduğu için atlanan: 824
- Simülasyon toplamları: Monte Carlo=412000000, Stres testi=206000000, Bootstrap=41200000
- Sonuçlandırılan tahmin: 0

## Veri kaynağı / sonuç doğrulama uyarıları
- Veri kaynağı uyarısı yok.

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-12 → 2026-12-19
- Başlama zamanı geçmiş bekleyen tahmin: 146
- Sağlayıcıdan alınan ham kayıt: 1589
- Tamamlanmış sonuç olarak kabul edilen: 1520
- Tahminle eşleşen maç: 0
- Eşleşmeyen tamamlanmış sonuç: 1520
- Sonuç akışında bulunmayan geçmiş tahmin: 146
- football: {'pending_past_kickoff_predictions': 69, 'provider_raw_records': 800, 'accepted_finished_results': 800, 'matched_prediction_fixtures': 0, 'unmatched_finished_results': 800, 'past_predictions_without_result': 69}
- basketball: {'pending_past_kickoff_predictions': 77, 'provider_raw_records': 789, 'accepted_finished_results': 720, 'matched_prediction_fixtures': 0, 'unmatched_finished_results': 720, 'past_predictions_without_result': 77}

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

Sunulan Kantitatif Risk Motoru (V8.0) raporunun eleştirel bir incelemesi aşağıdadır. İnceleme, paylaşılan sayısal verilere sadık kalınarak ve rapordaki kurallara tam uyularak yapılmıştır.

### 1. Veri Bütünlüğü ve Sistem Özeti
- **Kapsam:** Rapor, toplam 867 fikstür (649 futbol, 218 basketbol) üzerinden işlem yapmıştır. 
- **Durum Kodları:** Çoğu maçta "TAHMİN ZATEN KAYITLI" statüsü görülmektedir. Bazı müsabakalarda (örneğin *Chongqing U18 - Guangdong U18* veya *Fluminense RJ Youth - Team n54qllhd6eyqvy9*) `DataValidationError` nedeniyle analiz hatası alınmış veya veri kalitesi eşiğin altında kalmıştır (örn. *TTHL TDTT Gia Lai U19* ve *Halaba Ketema* maçlarında "VERİ KALİTESİ YETERSİZ" uyarısı verilmiştir).
- **Zaman Damgası:** Rapor 2026-12-19T23:20:07.683700+00:00 zaman mühürüne sahiptir.

### 2. İstatistiksel Kanıtlar vs. Model Sınırlamaları (Uyarılar)
Rapor, kullanılan matematiksel metodolojinin doğası gereği önemli model uyarıları barındırmaktadır. Bu uyarılar **istatistiksel kanıt** niteliğindedir ve göz ardı edilmemelidir:
- **Gol Oranları:** Futbol maçlarındaki gol olasılıkları, takımın attığı gol ile rakibin yediği gol ortalamalarının eşit ağırlıklı birleşimiyle hesaplanmıştır.
- **Eksik Düzeltmeler:** Temel sürüm olması sebebiyle lig ortalamaları, xG (beklenen gol), kadro/sakatlık raporları ve rakip gücü düzeltmeleri hesaplamalara dahil edilmemiştir.
- **Dağılım Sınırları:** Poisson varsayımı ve 12 gol dağılım sınırı model belirsizliği taşımaktadır.
- **Basketbol Yaklaşımı:** Basketbol maçlarında takım skor ortalamaları ile rakibin yediği sayı ortalamaları eşit ağırlıkla birleştirilmiştir. Standart sapma eksik olduğunda temkinli %10/8 sayı tabanı kullanılmış ve sabit 2.5 sayı saha avantajı varsayılmıştır.

### 3. Finansal ve Olasılıksal Değerlendirme
- **Beklenen Değer (EV) Eksikliği:** Raporda oranlar (bahis oranları) sağlanmadığı için Expected Value (EV) hesaplaması yapılmamıştır.
- **Bahis Kârlılığı:** Sistem kuralları gereği hiçbir bahis kârı vadedilmemekte ve olasılıkların bir kazanç garantisi taşımadığı açıkça belirtilmektedir.

### 4. Sonuçlandırma Kapsamı ve Performans
- Sonuçlandırma penceresi 2026-12-12 ile 2026-12-19 arasını kapsamaktadır.
- Sistemde tamamlanmış sonuç olarak kabul edilen 1520 ham kayıt bulunmasına rağmen, tahminle eşleşen maç sayısı 0'dır; dolayısıyla Brier skoru, Log-loss veya sınıflandırma doğruluğu gibi performans metrikleri `None` (hesaplanmamış/değersiz) olarak dönmüştür.
- Yapay zeka yorum sağlayıcıları (Gemini ve Openrouter) `NOT_RUN` durumundadır.

**Özet Değerlendirme:** Rapor, geniş bir fikstür havuzunda ham istatistiksel olasılık dağılımları sunmakta, ancak xG, sakatlık ve güncel oran verileri gibi gelişmiş düzeltmelerden yoksun temel bir Poisson/Normal dağılım motoru çalıştırmaktadır. Sayısal çıktılar modelin kendi kısıtları dahilinde tutarlıyken, dışsal bir doğrulama (kazanç veya performans başarısı açısından) henüz üretilmemiştir.
### Openrouter
- Durum: SUCCEEDED

**Skeptical Secondary Review — Quantitative Risk Engine V8.0 Report**

**Source of truth:** The supplied Python report is treated as the numerical authority. No external odds, results, or model code were independently verified.

---

### 1. Scope and fixture accounting
- **Total fixtures:** 867 (649 football, 218 basketball).
- **Analyzable matches:** 824.
- **Blocked for data quality:** 4.
- **Analysis errors:** 7 (e.g., insufficient home/away history for Chongqing U18–Guangdong U18, Van Xuan Dan Phuong U19–PVF-CAND U19, Thanh Hoa STC U19–Thể Công–Viettel U19 II, Naivas FC–Spitfire away_history; quality below 80/100 for Fluminense RJ Youth–Team n54qllhd6eyqvy9 and Vautour–AS Stade Mandji).
- **Quality insufficient:** TTHL TDTT Gia Lai U19–HVBD Nutifood U19 (67/100); Halaba Ketema–Gamo Chencha (71/100).
- **New pre-match predictions recorded:** 0.
- **Skipped (already recorded):** 824.
- **Finalized predictions:** 0.

### 2. Model methodology and stated limitations (from report)
Football:
- Goal probabilities derived from an equal-weighted blend of team goals scored and goals conceded.
- **No** league-average, xG, squad/injury, or opponent-strength adjustments in this basic version.
- Poisson assumption and a 12-goal distribution cap are acknowledged as sources of model uncertainty.

Basketball:
- Team scoring averages blended equally with opponent points-allowed averages.
- Normal-distribution approach with a fixed 2.5-point home advantage and a minimum 6-point standard-deviation base.
- **No** overtime, tempo, roster, injury, or league-based adjustments.

These are structural constraints of the model, not evidence of calibration or predictive accuracy.

### 3. Odds and Expected Value
- The report states: *“Oran verilmediği için EV hesaplanmadı”* (EV not calculated because odds were not provided).
- No market prices, implied odds, or expected-value figures are present. Probabilities should not be interpreted as betting prices or profit guarantees.

### 4. Outcome tracking and performance metrics
- **Result window:** 2026-12-12 → 2026-12-19.
- **Provider raw records:** 1,589.
- **Accepted finished results:** 1,520 (football: 800; basketball: 720).
- **Matched prediction fixtures:** 0.
- **Unmatched finished results:** 1,520.
- **Pending past kickoff predictions without result:** 146 (football: 69; basketball: 77).
- **Performance metrics:** Brier = None; Log-loss = None; threshold 0.5 classification accuracy = None; early-warning window ready = False.

**Implication:** Although 1,520 finished results exist in the provider feed, none were matched to a finalized prediction in this report. Therefore, no out-of-sample accuracy, calibration, or profitability can be assessed from this document.

### 5. AI commentary status
- Report header: Gemini = NOT_RUN; Openrouter = NOT_RUN.
- An appended commentary block appears at the end of the text, but it is **not** independent statistical validation. It does not alter the numerical outputs, and no second AI provider confirmed the results.

### 6. Data integrity observations
Duplicate fixture blocks with identical probabilities appear in the report, including but not limited to:
- Naivas FC – Spitfire (analysis error, listed twice)
- Ethiopia Nigd Bank – Hadiya Hossana (listed twice, identical probabilities)
- Fenerbahce U19 – Goztepe U19 (listed twice, identical probabilities)
- Al-Kahraba Club – Mosul FC (listed twice)
- Al-Mina'a SC – Al Jolan SC (listed twice)
- Al Shorta – Al Quwa Al Jawiya (listed twice)
- Al Talaba – Erbil SC (listed twice)
- Al Zawraa SC – Al Karma (listed twice)
- Ghaz Al Shamal – Al-Naft SC (listed twice)
- Karbala'a – Diyala (listed twice)
- Naft Missan – Al Gharraf (listed twice)
- Newroz SC – Al Karkh (listed twice)
- Zakho SC – Duhok SC (listed twice)
- Sultanbeyli-Gucu W – Fenerbahce SK Women (listed twice)
- FC MK Etancheite – Maniema Union (listed twice)

These duplications may indicate a feed or logging issue, but no cause can be inferred from the report alone.

### 7. Uncertainty and limitations
- All probabilities are model outputs under the stated assumptions; they are not calibrated against market odds or verified historical outcomes in this report.
- With zero finalized predictions and zero matched fixtures, there is **no performance evidence** (Brier, log-loss, accuracy, or ROI) available for review.
- The absence of odds means expected value and stake sizing cannot be evaluated.
- Duplicate entries and analysis errors reduce confidence in fixture completeness, though the magnitude of any impact cannot be quantified from this report alone.

**Bottom line:** The report generates probability estimates for a large fixture set, but it provides no validated performance record, no expected-value calculation, and no independent AI confirmation. Any use of these outputs for wagering or risk decisions carries unquantified model and data-integrity risk.

> AI yorumları Python hesaplamalarının yerine geçmez; iki sağlayıcının aynı görüşte olması bağımsız doğrulama değildir.
> Misli oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
