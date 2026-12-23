# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-23T11:56:35.642560+00:00
- Futbol fikstürü: 657
- Basketbol fikstürü: 156
- Analize uygun maç: 39
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-23T11:55:06.074059+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 6
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 31
- Zaten kayıtlı olduğu için atlanan: 769
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=19500000, Stres testi=9750000, Bootstrap=1950000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 53

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 800
- BELOW_MINIMUM_CONFIDENCE: 10
- ODDS_REQUIRED: 788
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 2
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 17/806 fikstür fiyatlandı; 182 etkinlik döndü; 17 tam kimlik eşleşmesi; 144 MBS=1 olmadığı için atlandı; 38 MBS=1 etkinlikten 17 tam kimlik eşleşmesi; 15 iddaa kaynaklı ek fikstür oluşturuldu; 72 SportScore takım araması; 0 arama bütçesi nedeniyle atlanan takım sorgusu; 46 takım slug eşleşmesi bulundu; 26 takım araması slug bulamadı; 15 ev sahibi ve 11 deplasman slug'ı bulunamadı; 9 gerçek takım adı uyuşmazlığı; 5 etkinlikte aynı saatte SportScore fikstürü yok; 7 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 13 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: [{'event_id': '3402771', 'iddaa_home': 'Milwaukee', 'iddaa_away': 'Minnesota', 'iddaa_competition': 'ABD Amerika Basketbol Ligi', 'kickoff_utc': '2026-12-24T01:00:00+00:00', 'same_time_fixture_candidate_count': 3, 'same_time_fixture_candidates': [{'home': 'Arizona State Sun Devils', 'away': 'Idaho Vandals', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Seton Hall Pirates', 'away': "St. John's Red Storm", 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'new orleans', 'away': 'oklahoma', 'competition': 'ABD Amerika Basketbol Ligi', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'new orleans', 'away': 'oklahoma', 'competition': 'ABD Amerika Basketbol Ligi'}]}, {'event_id': '3402783', 'iddaa_home': 'Memphis', 'iddaa_away': 'Toronto', 'iddaa_competition': 'ABD Amerika Basketbol Ligi', 'kickoff_utc': '2026-12-24T01:00:00+00:00', 'same_time_fixture_candidate_count': 3, 'same_time_fixture_candidates': [{'home': 'Arizona State Sun Devils', 'away': 'Idaho Vandals', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Seton Hall Pirates', 'away': "St. John's Red Storm", 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'new orleans', 'away': 'oklahoma', 'competition': 'ABD Amerika Basketbol Ligi', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'new orleans', 'away': 'oklahoma', 'competition': 'ABD Amerika Basketbol Ligi'}]}, {'event_id': '3400919', 'iddaa_home': 'Le Mans', 'iddaa_away': 'Olimp Ljubljana', 'iddaa_competition': 'Eurocup', 'kickoff_utc': '2026-12-23T19:00:00+00:00', 'same_time_fixture_candidate_count': 8, 'same_time_fixture_candidates': [{'home': 'Zlatibor', 'away': 'KK Cedevita Junior', 'competition': 'Adriatic Basketball D2', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Asseco Arka Gdynia', 'away': 'Artego Bydgoszcz', 'competition': 'Polska Liga Koszykowk', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Eiffeltowers Den Bosch', 'away': 'Leiden', 'competition': 'BNXT', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Robert Morris Colonials', 'away': 'Ohio Bobcats', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Limoges', 'away': 'Gravelines-Dunkerque', 'competition': 'Ligue Nationale de Basket Pro A', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'RASTA Vechta', 'away': 'Subotica Spartak', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'reyer venezia', 'away': 'maxima roma', 'competition': 'Eurocup', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'maccabi tel aviv', 'away': 'anadolu efes', 'competition': 'Euroleague', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'reyer venezia', 'away': 'maxima roma', 'competition': 'Eurocup'}]}]; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball D2', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Angolan Girabola League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-16 → 2026-12-23
- Sonuç akışından kabul edilen tamamlanmış kayıt: 35
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 18
- Toplam kabul edilen tamamlanmış kayıt: 53
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 53
- Başlama zamanı geçmiş bekleyen tahmin: 179
- Sağlayıcıdan alınan ham kayıt: 936
- Tamamlanmış sonuç olarak kabul edilen: 53
- Tahminle eşleşen maç: 53
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 126
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 126

### Football
- Başlamış bekleyen tahmin: 78
- Ham sonuç kaydı: 443
- Bekleyen tahminlerle kesin eşleşen ham aday: 3
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 440
- Sonuç akışında kabul edilen tamamlanmış sonuç: 3
- Detay sorgusuyla eklenen tamamlanmış sonuç: 3
- Toplam kabul edilen tamamlanmış sonuç: 6
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 6
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 6
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 72
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 72
- Bu sporda yeni sonuçlandırılan tahmin: 6
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 38
- Detay aramasıyla doğrulanan: 3
- Tamamlanmamış/geçersiz detay yanıtı: 26
- Maç kimliği uyuşmazlığı: 5
- Detay isteği hatası: 6
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "4wyrn4hyeo56q86", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "9a397b9a95f7259dbd466c219c5536c691bf37bc9ec0e5edc612c58ba9af96e3", "provider_away": "LD Alajuelense", "provider_competition": "Costa Rica Primera Division", "provider_home": "CS Cartagines", "provider_id": "4wyrn4hyeo56q86", "provider_time": "2026-12-27T02:00:00+00:00", "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"lookup_candidate": "2y8m4zhvjg2xql0", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "b7c849422de9bacd5098cd10fa55e2f6386fb1f92c72e9480b934c4b33acc68d", "result_event": {"away": "Al Rabita Al Silaim", "away_slug": "al-rabita-al-silaim", "competition": "Sudanese Premier League", "competition_slug": "sudanese-premier-league", "home": "Al-Hilal Omdurman B", "home_slug": "al-hilal-omdurman-b", "kickoff": "2026-12-22T13:00:00+00:00", "provider_match_id": "2y8m4zhvjg2xql0"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l7oqdehgv676r51", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "fb923523778ea5412d85c5f1ff67f89d5ef60a14740429cae46ec642474f5155", "provider_away": "Bournemouth AFC U21", "provider_competition": "English U21 Premier League", "provider_home": "Newcastle U21", "provider_id": "l7oqdehgv676r51", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-21T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 101
- Ham sonuç kaydı: 493
- Bekleyen tahminlerle kesin eşleşen ham aday: 32
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 461
- Sonuç akışında kabul edilen tamamlanmış sonuç: 32
- Detay sorgusuyla eklenen tamamlanmış sonuç: 15
- Toplam kabul edilen tamamlanmış sonuç: 47
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 47
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 47
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 54
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 54
- Bu sporda yeni sonuçlandırılan tahmin: 47
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 61
- Detay aramasıyla doğrulanan: 15
- Tamamlanmamış/geçersiz detay yanıtı: 23
- Maç kimliği uyuşmazlığı: 2
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "provider_away": "Killester Dublin", "provider_competition": "Basketball Ireland", "provider_home": "Eanna", "provider_id": "pxwrx5tx4z19qyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "x7lm73t36ogzr2w", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "33fe0e676bfd48d26435620ef89b18aa61c439fee7726a3be6db18fde14f5864", "provider_away": "Spirou Charleroi", "provider_competition": "BNXT", "provider_home": "Kangoeroes Mechelen", "provider_id": "x7lm73t36ogzr2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"lookup_candidate": "cbbd_376147", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "46d1b6897c85feade61dfb1d8461abb86874b48443389727c42ff130e10f7577", "result_event": {"away": "Coastal Carolina Chanticleers", "away_slug": "coastal-carolina-chanticleers", "competition": "NCAA Division I Men's Basketball", "competition_slug": "ncaa-division-i-mens-basketball", "home": "William & Mary Tribe", "home_slug": "william-mary-tribe", "kickoff": "2026-12-22T17:00:00+00:00", "provider_match_id": "cbbd_376147"}}
- Detay araması örneği: {"lookup_candidate": "dj2ry7teog3lr1z", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "536efe060a9d5fa7004ffe29732b97f3e471b0f0a129b80a683f2425c6d70194", "result_event": {"away": "Mallorca W", "away_slug": "mallorca-w", "competition": "Liga Femenina de Baloncesto", "competition_slug": "liga-femenina-de-baloncesto", "home": "Estudiantes Women", "home_slug": "estudiantes-women", "kickoff": "2026-12-22T18:30:00+00:00", "provider_match_id": "dj2ry7teog3lr1z"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "euro-nickel-vs-kk-kumanovo-2009", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "41914c01130acd4c55153b8c2543e1e6adee01578c88c7e612f72c52c70c3cb9", "provider_away": "Euro Nickel", "provider_competition": "Macedonian First League", "provider_home": "KK Kumanovo 2009", "provider_id": "k82re8t073nxrep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-20T16:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 833
- Pazar gözlemi: 12442
- Brier: 0.1657146042072206
- Log-loss: 0.48362707572669544
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7440925896158174
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- 10 tahminlik erken uyarı penceresi hazır: True

### Yalnızca tüm güvenlik kapılarını geçen bahis önerileri
- Nitelikli öneri sayısı: 0
- Sonucu doğrulanmış nitelikli öneri: 0
- Sonuç bekleyen nitelikli öneri: 0
- Kazanma oranı: HESAPLANAMADI
- Kazanç/kayıp: 0/0
- 1 birim sabit bahis varsayımıyla net birim: HESAPLANAMADI
- ROI: HESAPLANAMADI
- Ölçüm kuralı: Only persisted picks passing MBS=1, exact iddaa.com quote/parity, freshness <=15 minutes, data quality >=75, model/MC/stress/bootstrap probability >=70%, and bootstrap 95% lower bound >=70%. One unit flat stake; excludes commission.
- Not: Gerçek bahis kazanma oranı yalnızca kaydedilmiş, tüm kapıları geçmiş öneriler sonuçlandığında hesaplanır. Genel pazar doğruluğu bu oranın yerine geçmez.

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: FAILED
- Hata kodu: REVIEW_SERVICE_ERROR

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
