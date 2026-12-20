# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-20T22:33:19.690846+00:00
- Futbol fikstürü: 654
- Basketbol fikstürü: 185
- Analize uygun maç: 832
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Misli oran snapshot zamanı: YOK
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 7
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 11
- Zaten kayıtlı olduğu için atlanan: 821
- Daha önce kaydedilmiş aynı maç/profil/model tahminlerinde simülasyonlar tekrar çalıştırılmaz.
- Simülasyon toplamları: Monte Carlo=5500000, Stres testi=2750000, Bootstrap=550000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 85

## Veri kaynağı / sonuç doğrulama uyarıları
- Misli oran snapshot bulunamadı; EV hesaplanmadı ve yeni kayıtlar ODDS_REQUIRED olarak işaretlendi.

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-13 → 2026-12-20
- Sonuç akışından kabul edilen tamamlanmış kayıt: 1533
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 79
- Toplam kabul edilen tamamlanmış kayıt: 1612
- Yinelenen aynı-olay sonuç kayıtları: 4
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 85
- Başlama zamanı geçmiş bekleyen tahmin: 139
- Sağlayıcıdan alınan ham kayıt: 1589
- Tamamlanmış sonuç olarak kabul edilen: 1612
- Tahminle eşleşen maç: 85
- Eşleşmeyen tamamlanmış sonuç: 1527
- Sonuç akışında bulunmayan geçmiş tahmin: 54
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 54

### Football
- Başlamış bekleyen tahmin: 57
- Ham sonuç kaydı: 800
- Sonuç akışında kabul edilen tamamlanmış sonuç: 800
- Detay sorgusuyla eklenen tamamlanmış sonuç: 41
- Toplam kabul edilen tamamlanmış sonuç: 841
- Aynı olaya ait yinelenen sonuç kaydı: 4
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 46
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 46
- Eşleşmeyen tamamlanmış sonuç: 795
- Sonucu bulunmayan geçmiş tahmin: 11
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 11
- Bu sporda yeni sonuçlandırılan tahmin: 46
- Detay araması denemesi: 57
- Detay aramasıyla doğrulanan: 41
- Tamamlanmamış/geçersiz detay yanıtı: 11
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 5
- Detay araması örneği: {"lookup_candidate": "n54qllh423dyqvy", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "30d951be97acae72d4ed211a9d622cb6ed57e562e19f6a7321d1645a60f422cc", "result_event": {"away": "Valletta FCWomen", "away_slug": "valletta-fcwomen", "competition": "Malta Women's Division 1", "competition_slug": "malta-womens-division-1", "home": "Swieqi United Women", "home_slug": "swieqi-united-women", "kickoff": "2026-12-19T19:30:00+00:00", "provider_match_id": "n54qllh423dyqvy"}}
- Detay araması örneği: {"lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "2y8m4zhvje7vql0", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "ef1dfa5b1c518f12b6a912f39b8c891d27d01cfa4cd6fdc7f861190c027ef2be", "result_event": {"away": "Falcon FC", "away_slug": "falcon-fc", "competition": "International Club Friendly", "competition_slug": "international-club-friendly", "home": "Fluminense de Feira BA", "home_slug": "fluminense-de-feira-ba", "kickoff": "2026-12-19T18:10:00+00:00", "provider_match_id": "2y8m4zhvje7vql0"}}
- Detay araması örneği: {"lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "score_keys": [], "status": "upcoming"}
- Detay araması örneği: {"lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "score_keys": [], "status": "upcoming"}
- Bekleyen tahmin örneği: {"away": "Valletta FCWomen", "competition": "Malta Women's Division 1", "home": "Swieqi United Women", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "n54qllh423dyqvy"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "Falcon FC", "competition": "International Club Friendly", "home": "Fluminense de Feira BA", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "2y8m4zhvje7vql0"}
- Eşleşmeyen sonuç örneği: {"away": "Inter F.A", "away_slug": "inter-fa", "competition": "El Salvador Primera Division", "competition_slug": "el-salvador-primera-division", "home": "Luis Angel Firpo", "home_slug": "luis-angel-firpo", "kickoff": "2026-12-13T00:00:00+00:00", "provider_match_id": "4jwq2ghgk79jm0v"}
- Eşleşmeyen sonuç örneği: {"away": "Deportivo Mixco", "away_slug": "deportivo-mixco", "competition": "Guatemala Liga Nacional", "competition_slug": "guatemala-liga-nacional", "home": "CSD Municipal", "home_slug": "csd-municipal", "kickoff": "2026-12-13T00:00:00+00:00", "provider_match_id": "6ypq3nhk5479md7"}
- Eşleşmeyen sonuç örneği: {"away": "SV Leo Victor", "away_slug": "sv-leo-victor", "competition": "Suriname Major League", "competition_slug": "suriname-major-league", "home": "SV Robinhood", "home_slug": "sv-robinhood", "kickoff": "2026-12-13T00:00:00+00:00", "provider_match_id": "k82rekh29xk6rep"}

### Basketball
- Başlamış bekleyen tahmin: 82
- Ham sonuç kaydı: 789
- Sonuç akışında kabul edilen tamamlanmış sonuç: 733
- Detay sorgusuyla eklenen tamamlanmış sonuç: 38
- Toplam kabul edilen tamamlanmış sonuç: 771
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 39
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 39
- Eşleşmeyen tamamlanmış sonuç: 732
- Sonucu bulunmayan geçmiş tahmin: 43
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 43
- Bu sporda yeni sonuçlandırılan tahmin: 39
- Detay araması denemesi: 132
- Detay aramasıyla doğrulanan: 38
- Tamamlanmamış/geçersiz detay yanıtı: 93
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
- Eşleşmeyen sonuç örneği: {"away": "Charlotte Hornets", "away_slug": "charlotte-hornets", "competition": "National Basketball Association", "competition_slug": "national-basketball-association", "home": "Washington Wizards", "home_slug": "washington-wizards", "kickoff": "2026-12-13T00:00:00+00:00", "provider_match_id": "4jwq25tz29o6q0v"}
- Eşleşmeyen sonuç örneği: {"away": "Samford Bulldogs", "away_slug": "samford-bulldogs", "competition": "NCAA Division I Men's Basketball", "competition_slug": "ncaa-division-i-mens-basketball", "home": "Presbyterian Blue Hose", "home_slug": "presbyterian-blue-hose", "kickoff": "2026-12-13T00:00:00+00:00", "provider_match_id": "cbbd_375791"}
- Eşleşmeyen sonuç örneği: {"away": "Siena Saints", "away_slug": "siena-saints", "competition": "NCAA Division I Men's Basketball", "competition_slug": "ncaa-division-i-mens-basketball", "home": "UAlbany Great Danes", "home_slug": "ualbany-great-danes", "kickoff": "2026-12-13T00:00:00+00:00", "provider_match_id": "cbbd_375803"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 359
- Pazar gözlemi: 5346
- Brier: 0.16375750970560699
- Log-loss: 0.47558865684152507
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7424242424242424
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

### Rapor İncelemesi ve Eleştirel Değerlendirme

Sunulan **Quantitative Risk Engine V8.0** raporu, futbol ve basketbol müsabakaları için geniş kapsamlı istatistiksel olasılık dağılımları ve model metadataları içermektedir. Belirtilen kısıtlamalar ve kurallar çerçevesinde, veri setinin ve sistemin yapısı şu şekilde değerlendirilmiştir:

1. **Veri Kalitesi Eşiği:** 
   Rapor genelinde uygulanan ve metadatada belirtilen yetkili minimum veri kalitesi eşiği **75/100**'dür. Listelenen maçların büyük çoğunluğunun (örneğin *Potters Tigers FC - Garden Stars FC* 95/100, *Lazio U20 - Verona U20* 87/100) bu eşiği başarıyla aştığı görülmektedir. Ancak kalitesi 75'in altında kalan bazı satırlar için (örneğin *Halaba Ketema - Gamo Chencha* 71/100 veya *Al Sahel - Al-Qalah* 65/100) sistemin "VERİ KALİTESİ YETERSİZ" kararı üreterek filtreleme mekanizmasını doğru şekilde çalıştırdığı doğrulanmaktadır.

2. **Oran ve EV Durumu:** 
   Meta verilerde açıkça belirtildiği üzere, **Misli oran snapshot bulunamamıştır**. Bu nedenle Expected Value (EV) hesaplamaları yapılmamış, bahis adayları üretilmemiş ve finansal getiri veya kârlılık vadedilmemiştir. Sınırlandırmalara tam uyum sağlanarak istatistiksel veriler yorumsuz bırakılmıştır.

3. **Model Varsayımları ve Sınırlandırmalar:** 
   Model uyarılarında da vurgulandığı gibi;
   - Gol/sayı oranları takım ortalamalarının eşit ağırlıklı birleşimiyle hesaplanmaktadır.
   - Lig ortalaması, xG (beklenen gol), kadro/sakatlık ve rakip güç düzeltmeleri **bu temel sürümde yer almamaktadır**.
   - Poisson varsayımı ve gol dağılım sınırları (futbol için 12 gol sınırı vb.) model belirsizliği taşımaktadır.
   Bu teknik kısıtlar, olasılıkların ham istatistiksel eğilimlere dayandığını ve dinamik dış faktörleri (sakatlık, hava durumu vb.) içermediğini açıkça ortaya koymaktadır.

4. **Metodolojik Tutarlılık:** 
   Simülasyon toplamları (Monte Carlo, Stres testi, Bootstrap) ile doğrulama metrikleri (Brier skoru: `0.1637`, Log-loss: `0.4755`) sistemin arka planda geniş bir iterasyon döngüsüyle çalıştığını ancak bu çıktıların yalnızca analitik birer rehber niteliğinde olduğunu, kesinlik veya kazanç garantisi barındırmadığını net bir biçimde teyit etmektedir.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Misli oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
