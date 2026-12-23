# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-23T11:12:27.105139+00:00
- Futbol fikstürü: 645
- Basketbol fikstürü: 140
- Analize uygun maç: 31
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-23T11:11:13.581571+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 6
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 25
- Zaten kayıtlı olduğu için atlanan: 739
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=15500000, Stres testi=7750000, Bootstrap=1550000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 26

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 764
- BELOW_MINIMUM_CONFIDENCE: 6
- ODDS_REQUIRED: 757
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 1
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 8/770 fikstür fiyatlandı; 189 etkinlik döndü; 8 tam kimlik eşleşmesi; 151 MBS=1 olmadığı için atlandı; 38 MBS=1 etkinlikten 8 tam kimlik eşleşmesi; 6 iddaa kaynaklı ek fikstür oluşturuldu; 40 SportScore takım araması; 27 ev sahibi ve 24 deplasman slug'ı bulunamadı; 10 gerçek takım adı uyuşmazlığı; 7 etkinlikte aynı saatte SportScore fikstürü yok; 12 etkinlikte aynı saat/lig fikstürü yok; 1 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 9 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: [{'event_id': '3400907', 'iddaa_home': 'Bakken Bears', 'iddaa_away': 'Denizli Basket', 'iddaa_competition': 'Europe Kupası', 'sportscore_fixtures': [{'home': 'Bakken Bears', 'away': 'Denizli Basket', 'competition': 'FIBA Europe Cup'}], 'kickoff_utc': '2026-12-23T17:30:00+00:00'}]; örnek takım uyuşmazlıkları: [{'event_id': '3402776', 'iddaa_home': 'Atlanta', 'iddaa_away': 'Detroit', 'iddaa_competition': 'ABD Amerika Basketbol Ligi', 'kickoff_utc': '2026-12-24T00:00:00+00:00', 'same_time_fixture_candidate_count': 2, 'same_time_fixture_candidates': [{'home': 'Orlando Magic', 'away': 'Charlotte Hornets', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Dayton Flyers', 'away': 'SE Louisiana Lions', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Orlando Magic', 'away': 'Charlotte Hornets', 'competition': 'National Basketball Association'}]}, {'event_id': '3402775', 'iddaa_home': 'Miami', 'iddaa_away': 'Chicago', 'iddaa_competition': 'ABD Amerika Basketbol Ligi', 'kickoff_utc': '2026-12-24T00:30:00+00:00', 'same_time_fixture_candidate_count': 3, 'same_time_fixture_candidates': [{'home': 'Boston Celtics', 'away': 'Portland Trail Blazers', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Brooklyn Nets', 'away': 'San Antonio Spurs', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'New York Knicks', 'away': 'Utah Jazz', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Boston Celtics', 'away': 'Portland Trail Blazers', 'competition': 'National Basketball Association'}, {'home': 'Brooklyn Nets', 'away': 'San Antonio Spurs', 'competition': 'National Basketball Association'}, {'home': 'New York Knicks', 'away': 'Utah Jazz', 'competition': 'National Basketball Association'}]}, {'event_id': '3400919', 'iddaa_home': 'Le Mans', 'iddaa_away': 'Olimp Ljubljana', 'iddaa_competition': 'Eurocup', 'kickoff_utc': '2026-12-23T19:00:00+00:00', 'same_time_fixture_candidate_count': 6, 'same_time_fixture_candidates': [{'home': 'Asseco Arka Gdynia', 'away': 'Artego Bydgoszcz', 'competition': 'Polska Liga Koszykowk', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Eiffeltowers Den Bosch', 'away': 'Leiden', 'competition': 'BNXT', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Robert Morris Colonials', 'away': 'Ohio Bobcats', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Limoges', 'away': 'Gravelines-Dunkerque', 'competition': 'Ligue Nationale de Basket Pro A', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'RASTA Vechta', 'away': 'Subotica Spartak', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'reyer venezia', 'away': 'maxima roma', 'competition': 'Eurocup', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'reyer venezia', 'away': 'maxima roma', 'competition': 'Eurocup'}]}]; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Angolan Girabola League', 'Australia A-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-16 → 2026-12-23
- Sonuç akışından kabul edilen tamamlanmış kayıt: 9
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 17
- Toplam kabul edilen tamamlanmış kayıt: 26
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 26
- Başlama zamanı geçmiş bekleyen tahmin: 197
- Sağlayıcıdan alınan ham kayıt: 913
- Tamamlanmış sonuç olarak kabul edilen: 26
- Tahminle eşleşen maç: 26
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 171
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 171

### Football
- Başlamış bekleyen tahmin: 84
- Ham sonuç kaydı: 433
- Bekleyen tahminlerle kesin eşleşen ham aday: 9
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 424
- Sonuç akışında kabul edilen tamamlanmış sonuç: 9
- Detay sorgusuyla eklenen tamamlanmış sonuç: 4
- Toplam kabul edilen tamamlanmış sonuç: 13
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 13
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 13
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 71
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 71
- Bu sporda yeni sonuçlandırılan tahmin: 13
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 44
- Detay aramasıyla doğrulanan: 4
- Tamamlanmamış/geçersiz detay yanıtı: 24
- Maç kimliği uyuşmazlığı: 5
- Detay isteği hatası: 7
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hyzgwwq86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e4fc8147b089dcacc361f36d3630796de92c62688081364fae2073b023764484", "provider_away": "Al Khor SC", "provider_competition": "Qatar League 2", "provider_home": "Al Bidda SC", "provider_id": "4wyrn4hyzgwwq86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-21T15:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "dj2ryohlwy8jq1z", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "fe08fec9cab2318fce3f7b64de06bf88119310ce8310e1d90dd6d707842f930c", "provider_away": "Fulham U21", "provider_competition": "English U21 Premier League", "provider_home": "Sunderland U21", "provider_id": "dj2ryohlwy8jq1z", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-21T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"lookup_candidate": "6ypq3nhk69zomd7", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "5bd1e71a363f13ad82d680f3d43a0957c06e3f12f2c80985f176c9cdce9d0c8a", "result_event": {"away": "Saint Eloi Lupopo", "away_slug": "saint-eloi-lupopo", "competition": "DR Congo Vodacom Ligue 1", "competition_slug": "dr-congo-vodacom-ligue-1", "home": "Malole", "home_slug": "malole", "kickoff": "2026-12-22T11:00:00+00:00", "provider_match_id": "6ypq3nhk69zomd7"}}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 113
- Ham sonuç kaydı: 480
- Bekleyen tahminlerle kesin eşleşen ham aday: 25
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 455
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 13
- Toplam kabul edilen tamamlanmış sonuç: 13
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 13
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 13
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 100
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 100
- Bu sporda yeni sonuçlandırılan tahmin: 13
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 73
- Detay aramasıyla doğrulanan: 13
- Tamamlanmamış/geçersiz detay yanıtı: 26
- Maç kimliği uyuşmazlığı: 1
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "provider_away": "Killester Dublin", "provider_competition": "Basketball Ireland", "provider_home": "Eanna", "provider_id": "pxwrx5tx4z19qyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "x7lm73t36ogzr2w", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "33fe0e676bfd48d26435620ef89b18aa61c439fee7726a3be6db18fde14f5864", "provider_away": "Spirou Charleroi", "provider_competition": "BNXT", "provider_home": "Kangoeroes Mechelen", "provider_id": "x7lm73t36ogzr2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"lookup_candidate": "pxwrx5txkzy1qyk", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "032e925fee4016f09b307ec6745e957f91f7b79814c4db0a9b5740896bc779ce", "result_event": {"away": "Hapoel Migdal Haemek", "away_slug": "hapoel-migdal-haemek", "competition": "Israel Basketball  League", "competition_slug": "israel-basketball-league", "home": "Hapoel Hevel Modiin", "home_slug": "hapoel-hevel-modiin", "kickoff": "2026-12-22T16:45:00+00:00", "provider_match_id": "pxwrx5txkzy1qyk"}}
- Detay araması örneği: {"lookup_candidate": "y0or5gtzp2d4qwz", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "e85702af73b5837972cf487c87cdcc75c484f0b0d6b419e38ec71b775d469959", "result_event": {"away": "RheinStars Köln", "away_slug": "rheinstars-koln", "competition": "2.Basketball Bundesliga ProA", "competition_slug": "2basketball-bundesliga-proa", "home": "Heidelberg", "home_slug": "heidelberg", "kickoff": "2026-12-22T18:00:00+00:00", "provider_match_id": "y0or5gtzp2d4qwz"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_373257", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "4d3a97341e9e8933f4e63fa4ae3c9de36a72ec3ab27bf136213eddb921384c46", "provider_away": "Wright State Raiders", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "Miami (OH) RedHawks", "provider_id": "cbbd_373257", "provider_scores": {"away": "0", "home": "0"}, "provider_time": "2026-12-23T00:00:00+00:00", "score_keys": [], "status": "finished", "status_text": "Finished"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 780
- Pazar gözlemi: 11606
- Brier: 0.16970990547186335
- Log-loss: 0.49409031579749424
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7361709460623815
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
- Ölçüm kuralı: Only persisted picks passing MBS=1, exact iddaa.com quote/parity, freshness <=15 minutes, data quality >=80, model/MC/stress/bootstrap probability >=70%, and bootstrap 95% lower bound >=70%. One unit flat stake; excludes commission.
- Not: Gerçek bahis kazanma oranı yalnızca kaydedilmiş, tüm kapıları geçmiş öneriler sonuçlandığında hesaplanır. Genel pazar doğruluğu bu oranın yerine geçmez.

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: FAILED
- Hata kodu: REVIEW_SERVICE_ERROR

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
