# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-21T09:30:07.789712+00:00
- Futbol fikstürü: 753
- Basketbol fikstürü: 215
- Analize uygun maç: 29
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- iddaa.com oran snapshot zamanı: YOK
- Oran verisi kaynağı: YOK
- iddaa.com fiyat paritesi: UYGULANAMAZ
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 8
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 29
- Zaten kayıtlı olduğu için atlanan: 920
- Daha önce kaydedilmiş aynı maç/profil/model tahminlerinde simülasyonlar tekrar çalıştırılmaz.
- Simülasyon toplamları: Monte Carlo=14500000, Stres testi=7250000, Bootstrap=1450000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 17

## Veri kaynağı / sonuç doğrulama uyarıları
- Dino iddaa API erişimi/eşleştirmesi başarısız (DataSourceError); yalnızca taze manuel iddaa.com snapshot varsa yedek olarak kullanılacak. iddaa.com oranı yok; EV hesaplanmayacak ve kayıtlar ODDS_REQUIRED kalacak.

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-14 → 2026-12-21
- Sonuç akışından kabul edilen tamamlanmış kayıt: 1375
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 10
- Toplam kabul edilen tamamlanmış kayıt: 1385
- Yinelenen aynı-olay sonuç kayıtları: 4
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 17
- Başlama zamanı geçmiş bekleyen tahmin: 58
- Sağlayıcıdan alınan ham kayıt: 1428
- Tamamlanmış sonuç olarak kabul edilen: 1385
- Tahminle eşleşen maç: 17
- Eşleşmeyen tamamlanmış sonuç: 1368
- Sonuç akışında bulunmayan geçmiş tahmin: 41
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 41

### Football
- Başlamış bekleyen tahmin: 19
- Ham sonuç kaydı: 707
- Sonuç akışında kabul edilen tamamlanmış sonuç: 706
- Detay sorgusuyla eklenen tamamlanmış sonuç: 2
- Toplam kabul edilen tamamlanmış sonuç: 708
- Aynı olaya ait yinelenen sonuç kaydı: 4
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 2
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 2
- Eşleşmeyen tamamlanmış sonuç: 706
- Sonucu bulunmayan geçmiş tahmin: 17
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 17
- Bu sporda yeni sonuçlandırılan tahmin: 2
- Detay araması denemesi: 23
- Detay aramasıyla doğrulanan: 2
- Tamamlanmamış/geçersiz detay yanıtı: 17
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 4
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
- Başlamış bekleyen tahmin: 39
- Ham sonuç kaydı: 721
- Sonuç akışında kabul edilen tamamlanmış sonuç: 669
- Detay sorgusuyla eklenen tamamlanmış sonuç: 8
- Toplam kabul edilen tamamlanmış sonuç: 677
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 15
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 15
- Eşleşmeyen tamamlanmış sonuç: 662
- Sonucu bulunmayan geçmiş tahmin: 24
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 24
- Bu sporda yeni sonuçlandırılan tahmin: 15
- Detay araması denemesi: 49
- Detay aramasıyla doğrulanan: 8
- Tamamlanmamış/geçersiz detay yanıtı: 40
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
- Toplam sonuçlandırılmış tahmin: 396
- Pazar gözlemi: 5924
- Brier: 0.1596339919280818
- Log-loss: 0.46443411921000893
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.74949358541526
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

**KANTİTATİF RİSK MOTORU V8.0 – RAPOR DEĞERLENDİRMESİ**

### 1. Veri Kalitesi ve Eşik Uyumluluğu
* **Yazar/Sistem Veri Kalitesi Eşiği:** 75/100 (Yetkili eşik değiştirilmemiştir).
* **Değerlendirme:** Raporda yer alan maçların veri kalitesi skorları incelendiğinde; bazı müsabakaların (örn. *Bengaluru U21 - Team 1l4rjnh3y22m7vx* (54/100) ve *Al Sahel - Al-Qalah* (65/100)) belirlenen 75/100 minimum eşiğin altında kaldığı ve **"VERİ KALİTESİ YETERSİZ"** kararıyla filtrelendiği görülmektedir. Bu durum, motorun kalite kontrol mekanizmalarının kuralına uygun çalıştığını göstermektedir.

### 2. Oran Durumu ve Bahis Filtreleri
* **iddaa.com Oran Durumu:** Raporda `iddaa.com oran snapshot bulunamadı; EV hesaplanmadı ve bahis adayı üretilmedi` ibaresi yer almaktadır. 
* **Bahis Filtresi:** Oran verisinin (`YOK`) ve iddaa fiyat paritesinin `UYGULANAMAZ` olması nedeniyle, yeni kaydedilen tahminlerin tamamında bahis filtresi `ODDS_REQUIRED | Pazar=None | Olasılık=None | Oran=None | EV=None` olarak kalmıştır. 
* **Kritik Kural:** Oran verisi ve Beklenen Değer (EV) hesaplaması bulunmadığından, **hiçbir şekilde bahis önerisi, seçimi veya kârlılık taahhüdü üretilmemiştir.**

### 3. İstatistiksel Kanıt vs. AI Yorumu Ayrımı
* **Deterministik Veriler:** Rapordaki tüm olasılık dağılımları (*home_win, draw, away_win, btts, over/under* vb.) ve veri kalitesi puanları Python tabanlı risk motorunun ham çıktısıdır.
* **AI Yorumu:** Yapay zekâ bu raporda yalnızca verileri aktaran ve formatlayan bir yorumcu konumundadır. Motorun matematiksel hesaplamalarına, oranlarına, olasılıklarına veya python raporuna müdahale edilmemiştir.

### 4. Model Uyarıları ve Belirsizlikler
Model çıktılarında açıkça belirtildiği üzere:
* Gol ve sayı oranları temel formüllere (eşit ağırlıklı birleşim ve Poisson / Normal dağılım varsayımları) dayanmaktadır.
* Lig ortalaması, detaylı xG, güncel kadro/sakatlık ve rakip gücü düzeltmeleri bu temel sürümde yer almamaktadır.
* Bu faktörler model belirsizliği taşımakta olup, hiçbir istatistiksel olasılık kesin sonuç garantisi veya bahis kazancı vadetmez.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> iddaa.com oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
