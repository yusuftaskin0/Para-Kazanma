# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-21T12:21:30.674808+00:00
- Futbol fikstürü: 750
- Basketbol fikstürü: 209
- Analize uygun maç: 7
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- iddaa.com oran snapshot zamanı: 2026-12-21T12:27:26+00:00
- Oran verisi kaynağı: dino.markets:iddaa_tr
- iddaa.com fiyat paritesi: DOĞRULANMADI — EV/value kapalı
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 6
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 7
- Zaten kayıtlı olduğu için atlanan: 946
- Daha önce kaydedilmiş aynı maç/profil/model tahminlerinde simülasyonlar tekrar çalıştırılmaz.
- Simülasyon toplamları: Monte Carlo=3500000, Stres testi=1750000, Bootstrap=350000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 20

## Veri kaynağı / sonuç doğrulama uyarıları
- Dino iddaa fiyat eşleştirme özeti: 0/958 fikstür fiyatlandı; 9 lig sorgulandı; ['football:Ethiopia Premier League', 'football:Ethiopian Higher League', 'football:Saudi Arabia Division 1', 'football:SAR L', 'football:Oman Professional League', 'football:UAE U19 Cup', 'football:Tanzanian Premier League', 'football:Kenyan Premier League'] eşleşmeyen lig. iddaa.com snapshot boş; EV hesaplanmayacak.

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-14 → 2026-12-21
- Sonuç akışından kabul edilen tamamlanmış kayıt: 13
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 7
- Toplam kabul edilen tamamlanmış kayıt: 20
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 20
- Başlama zamanı geçmiş bekleyen tahmin: 69
- Sağlayıcıdan alınan ham kayıt: 1465
- Tamamlanmış sonuç olarak kabul edilen: 20
- Tahminle eşleşen maç: 20
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 49
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 49

### Football
- Başlamış bekleyen tahmin: 39
- Ham sonuç kaydı: 737
- Bekleyen tahminlerle kesin eşleşen ham aday: 10
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 727
- Sonuç akışında kabul edilen tamamlanmış sonuç: 10
- Detay sorgusuyla eklenen tamamlanmış sonuç: 6
- Toplam kabul edilen tamamlanmış sonuç: 16
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 16
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 16
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 23
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 23
- Bu sporda yeni sonuçlandırılan tahmin: 16
- Detay araması denemesi: 34
- Detay aramasıyla doğrulanan: 6
- Tamamlanmamış/geçersiz detay yanıtı: 23
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 5
- Detay araması örneği: {"lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "score_keys": [], "status": "upcoming"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 30
- Ham sonuç kaydı: 728
- Bekleyen tahminlerle kesin eşleşen ham aday: 3
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 725
- Sonuç akışında kabul edilen tamamlanmış sonuç: 3
- Detay sorgusuyla eklenen tamamlanmış sonuç: 1
- Toplam kabul edilen tamamlanmış sonuç: 4
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 4
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 4
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 26
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 26
- Bu sporda yeni sonuçlandırılan tahmin: 4
- Detay araması denemesi: 46
- Detay aramasıyla doğrulanan: 1
- Tamamlanmamış/geçersiz detay yanıtı: 44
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

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 416
- Pazar gözlemi: 6212
- Brier: 0.1628146447721645
- Log-loss: 0.4728989828594699
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7445267224726336
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

### Quantitative Risk Engine V8.0 — Inceleme Raporu

**Rapor Tarihi/Zamanı:** 2026-12-21T12:21:30.674808+00:00  
**Veri Kalitesi Eşiği:** 80/100 (Yetkili minimum eşik)  
**Model Olasılığı Eşiği:** %70  

---

### 1. Veri ve Sistem Durumu Analizi

* **iddaa.com Oran Durumu:** Rapor metninde açıkça belirtildiği üzere, `iddaa.com` oran snapshot verisi bulunamamıştır. Buna bağlı olarak Beklenen Değer (EV) hesaplanmamış ve herhangi bir bahis adayı üretilmemiştir. Sİstem kuralları gereği oran verisi yoksa EV / value ve bahis kârlılığı söz konusu olamaz.
* **Fiyat Paritesi:** `DOĞRULANMADI — EV/value kapalı` durumundadır.
* **Veri Kalitesi Filtrelemesi:** Rapor genelinde, minimum veri kalitesi eşiği olan **80/100** altında kalan bazı maçlar sistem tarafından filtrelenmiştir (Örn: *Rimal Al Sahra U19 - Banni Yas U19* [83/100 olmasına rağmen veri kalitesi yetersiz etiketi almış], *WAC Casablanca Women - Hilal Athletic Nador (W)* [79], *Fluminense RJ Youth - Cruz Azul Jugend* [79], *Halaba Ketema - Gamo Chencha* [71], *Al Sahel - Al-Qalah* [65], *New Mexico State - Sagu American Indian* [65]). Bu durum, motorun kalite kontrol mekanizmalarının aktif çalıştığını göstermektedir.

---

### 2. İstatistiksel Bulgular ve Model Çıktıları

Analiz edilen ve yeni kaydedilen pre-match tahmin örnekleri (örneğin *Redbridge - Newmarket Town*, *FC Tevragh-Zeina - Kaedi FC*, *Carkit Rangers Reserves - Cliftonville Reserves*, *Linfield Reserves - Dungannon Swifts Reserves*, *Crusaders Reserves - Limavady United Reserves*, *Larne Reserves - Bangor U20*, ve basketbol kategorisinde *UTEP Miners - Kent State Golden Flashes*) için üretilen olasılık dağılımları, Poisson ve normal dağılım varsayımlarına dayanmaktadır.

* **Model Uyarıları:** 
  * Gol ve sayı oranları, takımların attığı ve rakibin yediği ortalamaların eşit ağırlıklı birleşimiyle hesaplanmıştır.
  * Lig ortalaması, xG (beklenen gol), kadro, sakatlık ve rakip gücü düzeltmeleri bu temel sürümde yer almamaktadır.
  * Poisson ve normal dağılım yaklaşımları model belirsizliği barındırmaktadır.

---

### 3. Performans ve Doğrulama Metrikleri

Python raporunun performans değerlendirme bölümündeki kümülatif veriler şu şekildedir:
* **Toplam Sonuçlandırılmış Tahmin:** 416
* **Pazar Gözlemi:** 6212
* **Brier Skoru:** 0.1628
* **Log-loss:** 0.4729
* **İkili Pazar Sınıflandırma Doğruluğu (%50 eşik):** %74.45
* **Erken Uyarı Penceresi:** Hazır (`True`)

---

### 4. Sonuç ve Eleştirel Değerlendirme

1. **Güvenilirlik:** Model, belirlenen 80/100 veri kalitesi eşiğine ve %70 olasılık filtresine sadık kalarak düşük kaliteli verileri ayıklamıştır.
2. **Bahis Üretimi:** `iddaa.com` oranları sağlanmadığı için sistem tamamen risk yönetimi, olasılık hesaplama ve veri kalitesi denetimi modunda çalışmış; kârlılık veya değer (value) iddiasında bulunmamıştır.
3. **AI Yorum Sınırı:** Sunulan tüm veriler tamamen deterministçi Python motoru çıktısı olup, AI yorumları yalnızca açıklayıcı niteliktedir ve hesaplanan hiçbir matematiksel çıktıyı, oranı veya seçimi değiştirmemiştir.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> iddaa.com oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
