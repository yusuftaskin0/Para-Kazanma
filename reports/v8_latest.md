# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T10:05:51.616679+00:00
- Futbol fikstürü: 759
- Basketbol fikstürü: 221
- Analize uygun maç: 206
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T10:16:17.086551+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 12
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 202
- Zaten kayıtlı olduğu için atlanan: 743
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=103000000, Stres testi=51500000, Bootstrap=10300000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 79

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 945
- BELOW_MINIMUM_CONFIDENCE: 4
- NO_POSITIVE_EXPECTED_VALUE: 1
- ODDS_REQUIRED: 940
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 5/957 fikstür fiyatlandı; 321 etkinlik döndü; 5 tam kimlik eşleşmesi; 277 MBS=1 olmadığı için atlandı; 3 gerçek takım adı uyuşmazlığı; 11 etkinlikte aynı saatte SportScore fikstürü yok; 24 etkinlikte aynı saat/lig fikstürü yok; 1 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 9 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: [{'event_id': '3466188', 'iddaa_home': 'Sanfrecce Hiroshima', 'iddaa_away': 'Gamba Osaka', 'iddaa_competition': 'Japonya İmparatorluk Kupası', 'sportscore_fixtures': [{'home': 'Sanfrecce Hiroshima', 'away': 'Gamba Osaka', 'competition': "Japanese Emperor's Cup"}], 'kickoff_utc': '2026-12-23T09:30:00+00:00'}]; örnek takım uyuşmazlıkları: [{'event_id': '3400939', 'iddaa_home': 'Beşiktaş', 'iddaa_away': 'Fenerbahçe', 'iddaa_competition': 'Euroleague', 'kickoff_utc': '2026-12-22T17:00:00+00:00', 'same_time_fixture_candidate_count': 10, 'same_time_fixture_candidates': [{'home': 'Srsni Pisek', 'away': 'BK Opava', 'competition': 'Narodni Basketbalova Liga', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'USK Prague', 'away': 'Basketbol Brno', 'competition': 'Narodni Basketbalova Liga', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Besiktas', 'away': 'Fenerbahçe Tarfin', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Sabah Baku', 'away': 'Rytas Vilnius', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'William & Mary Tribe', 'away': 'Coastal Carolina Chanticleers', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Tulane Green Wave', 'away': 'Western Kentucky Hilltoppers', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'IU Indianapolis Jaguars', 'away': 'Charleston Southern Buccaneers', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'AZS UMCS Lublin Women', 'away': 'Bochnia (W)', 'competition': 'Basket Liga Kobiet', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Sosnowiec Women', 'away': 'Energa Torun Women', 'competition': 'Basket Liga Kobiet', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Lietkabelis', 'away': 'Balkan Botevgrad', 'competition': 'EuroCup Basketball', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Besiktas', 'away': 'Fenerbahçe Tarfin', 'competition': 'EuroLeague'}]}, {'event_id': '3400935', 'iddaa_home': 'Hap Tel Aviv', 'iddaa_away': 'Partizan', 'iddaa_competition': 'Euroleague', 'kickoff_utc': '2026-12-22T18:45:00+00:00', 'same_time_fixture_candidate_count': 1, 'same_time_fixture_candidates': [{'home': 'Hapoel Tel Aviv', 'away': 'Partizan Mozzart Bet Beograd', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Hapoel Tel Aviv', 'away': 'Partizan Mozzart Bet Beograd', 'competition': 'EuroLeague'}]}, {'event_id': '3401191', 'iddaa_home': 'Washington', 'iddaa_away': 'Toronto', 'iddaa_competition': 'ABD Amerika Basketbol Ligi', 'kickoff_utc': '2026-12-23T00:00:00+00:00', 'same_time_fixture_candidate_count': 17, 'same_time_fixture_candidates': [{'home': 'Washington Wizards', 'away': 'Toronto Raptors', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Drake Bulldogs', 'away': 'Southern Illinois Salukis', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Charleston Cougars', 'away': 'South Florida Bulls', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Miami (OH) RedHawks', 'away': 'Wright State Raiders', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Radford Highlanders', 'away': 'Elon Phoenix', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'East Tennessee State Buccaneers', 'away': 'Furman Paladins', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Cincinnati Bearcats', 'away': 'Marist Red Foxes', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Georgia Tech Yellow Jackets', 'away': 'Longwood Lancers', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Fresno State Bulldogs', 'away': 'UC Santa Barbara Gauchos', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Boston College Eagles', 'away': 'Stonehill Skyhawks', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Washington Wizards', 'away': 'Toronto Raptors', 'competition': 'National Basketball Association'}]}]; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League', 'Australia W-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 33
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 46
- Toplam kabul edilen tamamlanmış kayıt: 79
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 79
- Başlama zamanı geçmiş bekleyen tahmin: 141
- Sağlayıcıdan alınan ham kayıt: 696
- Tamamlanmış sonuç olarak kabul edilen: 79
- Tahminle eşleşen maç: 79
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 62
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 62

### Football
- Başlamış bekleyen tahmin: 61
- Ham sonuç kaydı: 300
- Bekleyen tahminlerle kesin eşleşen ham aday: 1
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 299
- Sonuç akışında kabul edilen tamamlanmış sonuç: 1
- Detay sorgusuyla eklenen tamamlanmış sonuç: 32
- Toplam kabul edilen tamamlanmış sonuç: 33
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 33
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 33
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 28
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 28
- Bu sporda yeni sonuçlandırılan tahmin: 33
- Detay araması denemesi: 69
- Detay aramasıyla doğrulanan: 32
- Tamamlanmamış/geçersiz detay yanıtı: 26
- Maç kimliği uyuşmazlığı: 2
- Detay isteği hatası: 9
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "provider_away": "Vitoria SC (W)", "provider_competition": "Portugal Campeonato Nacional Feminino", "provider_home": "Braga Women", "provider_id": "8yomo4hykg4xq0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 80
- Ham sonuç kaydı: 396
- Bekleyen tahminlerle kesin eşleşen ham aday: 32
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 364
- Sonuç akışında kabul edilen tamamlanmış sonuç: 32
- Detay sorgusuyla eklenen tamamlanmış sonuç: 14
- Toplam kabul edilen tamamlanmış sonuç: 46
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 46
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 46
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 34
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 34
- Bu sporda yeni sonuçlandırılan tahmin: 46
- Detay araması denemesi: 64
- Detay aramasıyla doğrulanan: 14
- Tamamlanmamış/geçersiz detay yanıtı: 48
- Maç kimliği uyuşmazlığı: 2
- Detay isteği hatası: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4jwq25tz24jnq0v", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "606b788d0e6870dcbd5d4d0f91e929ee14950705899cf49bd03bdc0b49504cc4", "provider_away": "Zwolle", "provider_competition": "BNXT", "provider_home": "Feyenoord Basketbal Rotterdam", "provider_id": "4jwq25tz24jnq0v", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "23xmv1tp5opxmg8", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "f83daa591b608e0f7cb3193c6e84e2601b87df8df92c0233d292a7bd9907a0c5", "provider_away": "Costa Masnaga Women", "provider_competition": "Italian Lega Basket Serie A Women", "provider_home": "Famila Wuber Schio Women", "provider_id": "23xmv1tp5opxmg8", "provider_time": "2027-01-20T17:00:00+00:00", "status": "upcoming", "status_text": "To be determined"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "provider_away": "Killester Dublin", "provider_competition": "Basketball Ireland", "provider_home": "Eanna", "provider_id": "pxwrx5tx4z19qyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4gwjqyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "20f3005aa1ad6edeec08c92b31908a556549f3487104a513f5f90d9147f4088e", "provider_away": "Belgacom Liege Basket", "provider_competition": "BNXT", "provider_home": "Stella Artois Leuven Bears", "provider_id": "pxwrx5tx4gwjqyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "x7lm73t36ogzr2w", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "33fe0e676bfd48d26435620ef89b18aa61c439fee7726a3be6db18fde14f5864", "provider_away": "Spirou Charleroi", "provider_competition": "BNXT", "provider_home": "Kangoeroes Mechelen", "provider_id": "x7lm73t36ogzr2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 593
- Pazar gözlemi: 8816
- Brier: 0.16550523006255669
- Log-loss: 0.4817790267843602
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7417196007259528
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: FAILED
- Hata kodu: TIMEOUT

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
