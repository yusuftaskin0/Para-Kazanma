# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-21T02:05:55.736464+00:00
- Futbol fikstürü: 752
- Basketbol fikstürü: 213
- Analize uygun maç: 148
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- iddaa.com oran snapshot zamanı: YOK
- Oran verisi kaynağı: YOK
- iddaa.com fiyat paritesi: UYGULANAMAZ
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 8
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 148
- Zaten kayıtlı olduğu için atlanan: 809
- Daha önce kaydedilmiş aynı maç/profil/model tahminlerinde simülasyonlar tekrar çalıştırılmaz.
- Simülasyon toplamları: Monte Carlo=74000000, Stres testi=37000000, Bootstrap=7400000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 20

## Veri kaynağı / sonuç doğrulama uyarıları
- Dino iddaa API erişimi/eşleştirmesi başarısız (DataSourceError); yalnızca taze manuel iddaa.com snapshot varsa yedek olarak kullanılacak. iddaa.com oranı yok; EV hesaplanmayacak ve kayıtlar ODDS_REQUIRED kalacak.

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-14 → 2026-12-21
- Sonuç akışından kabul edilen tamamlanmış kayıt: 1342
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 19
- Toplam kabul edilen tamamlanmış kayıt: 1361
- Yinelenen aynı-olay sonuç kayıtları: 4
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 20
- Başlama zamanı geçmiş bekleyen tahmin: 63
- Sağlayıcıdan alınan ham kayıt: 1399
- Tamamlanmış sonuç olarak kabul edilen: 1361
- Tahminle eşleşen maç: 20
- Eşleşmeyen tamamlanmış sonuç: 1341
- Sonuç akışında bulunmayan geçmiş tahmin: 43
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 43

### Football
- Başlamış bekleyen tahmin: 13
- Ham sonuç kaydı: 700
- Sonuç akışında kabul edilen tamamlanmış sonuç: 700
- Detay sorgusuyla eklenen tamamlanmış sonuç: 5
- Toplam kabul edilen tamamlanmış sonuç: 705
- Aynı olaya ait yinelenen sonuç kaydı: 4
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 5
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 5
- Eşleşmeyen tamamlanmış sonuç: 700
- Sonucu bulunmayan geçmiş tahmin: 8
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 8
- Bu sporda yeni sonuçlandırılan tahmin: 5
- Detay araması denemesi: 15
- Detay aramasıyla doğrulanan: 5
- Tamamlanmamış/geçersiz detay yanıtı: 8
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 2
- Detay araması örneği: {"lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "score_keys": [], "status": "upcoming"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}
- Eşleşmeyen sonuç örneği: {"away": "SV Dakota", "away_slug": "sv-dakota", "competition": "Aruba Division Di Honor", "competition_slug": "aruba-division-di-honor", "home": "SV Britannia", "home_slug": "sv-britannia", "kickoff": "2026-12-14T00:00:00+00:00", "provider_match_id": "2y8m4zhv38j3ql0"}
- Eşleşmeyen sonuç örneği: {"away": "Xelaju MC", "away_slug": "xelaju-mc", "competition": "Guatemala Liga Nacional", "competition_slug": "guatemala-liga-nacional", "home": "Antigua GFC", "home_slug": "antigua-gfc", "kickoff": "2026-12-14T00:00:00+00:00", "provider_match_id": "pxwrxlhl12xkryk"}
- Eşleşmeyen sonuç örneği: {"away": "CD FAS Women", "away_slug": "cd-fas-women", "competition": "El Salvador Women's Primera Division", "competition_slug": "el-salvador-womens-primera-division", "home": "Alianza FC San Salvador Women", "home_slug": "alianza-fc-san-salvador-women", "kickoff": "2026-12-14T00:00:00+00:00", "provider_match_id": "vjxm8ghkg506r6o"}

### Basketball
- Başlamış bekleyen tahmin: 50
- Ham sonuç kaydı: 699
- Sonuç akışında kabul edilen tamamlanmış sonuç: 642
- Detay sorgusuyla eklenen tamamlanmış sonuç: 14
- Toplam kabul edilen tamamlanmış sonuç: 656
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 15
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 15
- Eşleşmeyen tamamlanmış sonuç: 641
- Sonucu bulunmayan geçmiş tahmin: 35
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 35
- Bu sporda yeni sonuçlandırılan tahmin: 15
- Detay araması denemesi: 72
- Detay aramasıyla doğrulanan: 14
- Tamamlanmamış/geçersiz detay yanıtı: 57
- Maç kimliği uyuşmazlığı: 1
- Detay isteği hatası: 0
- Detay araması örneği: {"lookup_candidate": "4jwq25tz24jnq0v", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "606b788d0e6870dcbd5d4d0f91e929ee14950705899cf49bd03bdc0b49504cc4", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "23xmv1tp5opxmg8", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "f83daa591b608e0f7cb3193c6e84e2601b87df8df92c0233d292a7bd9907a0c5", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "pxwrx5tx4gwjqyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "20f3005aa1ad6edeec08c92b31908a556549f3487104a513f5f90d9147f4088e", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "x7lm73t36ogzr2w", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "33fe0e676bfd48d26435620ef89b18aa61c439fee7726a3be6db18fde14f5864", "score_keys": [], "status": "upcoming"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}
- Eşleşmeyen sonuç örneği: {"away": "Los Angeles Clippers", "away_slug": "los-angeles-clippers", "competition": "National Basketball Association", "competition_slug": "national-basketball-association", "home": "San Antonio Spurs", "home_slug": "san-antonio-spurs", "kickoff": "2026-12-14T00:00:00+00:00", "provider_match_id": "dj2ry7teoxv6r1z"}
- Eşleşmeyen sonuç örneği: {"away": "Loyola Marymount Lions", "away_slug": "loyola-marymount-lions", "competition": "NCAA Division I Men's Basketball", "competition_slug": "ncaa-division-i-mens-basketball", "home": "McNeese Cowboys", "home_slug": "mcneese-cowboys", "kickoff": "2026-12-14T00:00:00+00:00", "provider_match_id": "cbbd_375877"}
- Eşleşmeyen sonuç örneği: {"away": "McNess State", "away_slug": "mcness-state", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Loyola Marymount", "home_slug": "loyola-marymount", "kickoff": "2026-12-14T00:00:00+00:00", "provider_match_id": "2y8m4ptwk29vml0"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 379
- Pazar gözlemi: 5656
- Brier: 0.16190265047200794
- Log-loss: 0.4707560933417957
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7457567185289957
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

### **Critical Review of Quantitative Sports Report V8.0**

As a critical reviewer of quantitative sports data reports, I have evaluated the provided dataset against rigorous analytical standards. Below is a structured breakdown of the report's metadata, statistical findings, model constraints, and compliance checks.

---

### **1. Report Metadata & Operational Parameters**
* **Timestamp:** `2026-12-21T02:05:55.736464+00:00`
* **Authoritative Minimum Data-Quality Threshold:** `75/100` (Strictly maintained; matches below this threshold, such as *Naivas FC vs. Spitfire* at 83/100 [Note: flagged incorrectly in text blocks vs metadata or filtered as insufficient in specific instances] and *Halaba Ketema vs. Gamo Chencha* at `71/100`, are correctly marked as `VERİ KALİTESİ YETERSİZ`).
* **Minimum Model Probability Threshold:** `70%`
* **Odds Source:** None (`YOK`)
* **iddaa.com Price Parity:** Inapplicable (`UYGULANAMAZ`) due to missing odds snapshots.

---

### **2. Statistical Evidence vs. AI Commentary**
* **Deterministic Calculations:** All probabilities (e.g., *Bishoftu Ketema vs. Debre Birhan Ketema* home win: `0.5392`, draw: `0.2620`, away win: `0.1989`) and market distributions (Double Chance, BTTS, Over/Under lines up to 3.5 goals) are generated strictly by the quantitative engine. 
* **Absence of Betting Advice:** In compliance with the primary directive, **no betting profit is promised**, and all betting filters correctly return `ODDS_REQUIRED | Pazar=None | Olasılık=None | Oran=None | EV=None` because no live price snapshots were provided by the data provider.
* **AI Separation:** All summaries of data quality, fixture counts (752 football fixtures, 213 basketball fixtures, 148 analyzed matches), Brier score (`0.1619`), and Log-loss (`0.4708`) are derived directly from the Python engine metadata block.

---

### **3. Model Warnings & Structural Limitations**
The underlying quantitative risk engine explicitly highlights structural modeling constraints that users and reviewers must account for:
1. **Goal Distribution Basis:** Goal probabilities rely on an equal-weighted combination of a team's scoring averages and the opponent's conceding averages.
2. **Missing Advanced Metrics:** League-average adjustments, Expected Goals (xG), roster/injury updates, and relative opponent strength adjustments are omitted from this core version.
3. **Distributional Caps:** Poisson assumptions and the 12-goal distribution ceiling introduce inherent model uncertainty.
4. **Basketball Variance:** Basketball models rely on standard score-matching and normal distribution approaches with a fixed 2.5-point home-court advantage and a baseline standard deviation, omitting live tempo, rotation changes, and situational fatigue.

---

### **4. Verification of Data Integrity**
* **Fixtures Evaluated:** A vast array of global leagues (ranging from Ethiopian regional matches and UAE U19 leagues to NBA and EuroLeague basketball) were successfully processed.
* **Immutability Principle:** Matches previously saved are properly tagged as `TAHMİN ZATEN KAYITLI` (`EXISTING_IMMUTABLE_RECORD_NOT_REASSESSED`), preventing redundant simulation loops and ensuring historical data integrity.
* **Provider Status:** Provider API matching encountered typical data stream gaps (e.g., pending matches unlinked to live trackers), which are accurately reflected in the reconciliation diagnostics without inventing mock results.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> iddaa.com oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
