# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-23T15:23:47.591191+00:00
- Futbol fikstürü: 648
- Basketbol fikstürü: 191
- Analize uygun maç: 44
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-23T15:22:07.251118+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 7
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 18
- Zaten kayıtlı olduğu için atlanan: 798
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=22000000, Stres testi=11000000, Bootstrap=2200000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 3

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 816
- BELOW_MINIMUM_CONFIDENCE: 16
- NO_POSITIVE_EXPECTED_VALUE: 2
- ODDS_REQUIRED: 794
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 4
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 30/823 fikstür fiyatlandı; 150 etkinlik döndü; 30 tam kimlik eşleşmesi; 115 MBS=1 olmadığı için atlandı; 35 MBS=1 etkinlikten 30 tam kimlik eşleşmesi; 24 iddaa kaynaklı ek fikstür oluşturuldu; 58 SportScore takım araması; 0 arama bütçesi nedeniyle atlanan takım sorgusu; 53 takım slug eşleşmesi bulundu; 5 takım araması slug bulamadı; 1 ev sahibi ve 4 deplasman slug'ı bulunamadı; slug bulunamayan takım örnekleri: [{'sport': 'football', 'query': 'Ahli Saudi', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['Al-Ahli Saudi FC U19', 'Al-Ahli Saudi FC Women', 'Al-Ahli Saudi FC Youth']}, {'sport': 'football', 'query': '1461 Trabzon FK', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'football', 'query': 'Muş Spor Kulübü', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'basketball', 'query': 'Olimp Ljubljana', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'basketball', 'query': 'Körfez Basket', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}]; slug araması başarısız etkinlik örnekleri: [{'event_id': '3489566', 'sport': 'football', 'home': 'Ahli Saudi', 'away': 'AL Nassr', 'home_slug_found': False, 'away_slug_found': True}, {'event_id': '3452275', 'sport': 'football', 'home': 'Alanyaspor', 'away': '1461 Trabzon FK', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3452266', 'sport': 'football', 'home': 'Galatasaray', 'away': 'Muş Spor Kulübü', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3400919', 'sport': 'basketball', 'home': 'Le Mans', 'away': 'Olimp Ljubljana', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3400903', 'sport': 'basketball', 'home': 'KB Bashkimi', 'away': 'Körfez Basket', 'home_slug_found': True, 'away_slug_found': False}]; arama hataları: []; 4 gerçek takım adı uyuşmazlığı; 0 etkinlikte aynı saatte SportScore fikstürü yok; 1 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 37 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: [{'event_id': '3452275', 'iddaa_home': 'Alanyaspor', 'iddaa_away': '1461 Trabzon FK', 'iddaa_competition': 'Türkiye Kupası', 'kickoff_utc': '2026-12-23T16:00:00+00:00', 'same_time_fixture_candidate_count': 7, 'same_time_fixture_candidates': [{'home': 'Renaissance de Berkane', 'away': 'Wydad Temara', 'competition': 'The Botola Pro', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Al-Hussein SC (Irbid)', 'away': 'Shabab Al Ordon', 'competition': 'Jordan Premier League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Alanyaspor', 'away': 'Hekimoglu Trabzon', 'competition': 'Turkish Cup', 'home_name_exact': True, 'away_name_exact': False}, {'home': 'USFAS Bamako', 'away': 'AS Real Bamako', 'competition': 'Mali Premiere Division', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Etehad Alreef', 'away': 'Al-Hala', 'competition': 'Bahrain Division 2', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'AS Kigali', 'away': 'APR FC', 'competition': 'Rwandan National League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Kortu FA', 'away': 'Nimba Kwado', 'competition': 'Liberian second Division', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Alanyaspor', 'away': 'Hekimoglu Trabzon', 'competition': 'Turkish Cup'}]}, {'event_id': '3452266', 'iddaa_home': 'Galatasaray', 'iddaa_away': 'Muş Spor Kulübü', 'iddaa_competition': 'Türkiye Kupası', 'kickoff_utc': '2026-12-23T17:30:00+00:00', 'same_time_fixture_candidate_count': 4, 'same_time_fixture_candidates': [{'home': 'Durban City FC', 'away': 'Chippa United', 'competition': 'South Africa Premier Soccer League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Vllaznia Shkoder', 'away': 'FK Vora', 'competition': 'Albanian Super league', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Galatasaray', 'away': 'Musspor', 'competition': 'Turkish Cup', 'home_name_exact': True, 'away_name_exact': False}, {'home': 'Pikine', 'away': 'AS Dakar Sacre Coeur', 'competition': 'Senegal Premier League Cup', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Galatasaray', 'away': 'Musspor', 'competition': 'Turkish Cup'}]}, {'event_id': '3400919', 'iddaa_home': 'Le Mans', 'iddaa_away': 'Olimp Ljubljana', 'iddaa_competition': 'Eurocup', 'kickoff_utc': '2026-12-23T19:00:00+00:00', 'same_time_fixture_candidate_count': 10, 'same_time_fixture_candidates': [{'home': 'Crvena Zvezda Belgrade', 'away': 'Baskonia Vitoria', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Zlatibor', 'away': 'KK Cedevita Junior', 'competition': 'Adriatic Basketball D2', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Asseco Arka Gdynia', 'away': 'Artego Bydgoszcz', 'competition': 'Polska Liga Koszykowk', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Eiffeltowers Den Bosch', 'away': 'Leiden', 'competition': 'BNXT', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Robert Morris Colonials', 'away': 'Ohio Bobcats', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Limoges', 'away': 'Gravelines-Dunkerque', 'competition': 'Ligue Nationale de Basket Pro A', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'RASTA Vechta', 'away': 'Subotica Spartak', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Maccabi Tel Aviv', 'away': 'Anadolu Efes Istanbul', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'maccabi tel aviv', 'away': 'anadolu efes', 'competition': 'Euroleague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'reyer venezia', 'away': 'maxima roma', 'competition': 'Eurocup', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'reyer venezia', 'away': 'maxima roma', 'competition': 'Eurocup'}]}, {'event_id': '3400903', 'iddaa_home': 'KB Bashkimi', 'iddaa_away': 'Körfez Basket', 'iddaa_competition': 'Europe Kupası', 'kickoff_utc': '2026-12-23T18:00:00+00:00', 'same_time_fixture_candidate_count': 5, 'same_time_fixture_candidates': [{'home': 'Zalgiris Kaunas', 'away': 'Valencia', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Wagner Seahawks', 'away': 'NJIT Highlanders', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Ratiopharm Ulm', 'away': 'PAOK B.C.', 'competition': 'EuroCup Basketball', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Wilki Morskie Szczecin', 'away': 'KK Parnu', 'competition': 'FIBA Europe Cup', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'ratiopharm ulm', 'away': 'paok', 'competition': 'Eurocup', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Wilki Morskie Szczecin', 'away': 'KK Parnu', 'competition': 'FIBA Europe Cup'}]}]; Ayrıntılı, yapılandırılmış eşleşme teşhisi: reports/iddaa_matching_latest.json. eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball D2', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-16 → 2026-12-23
- Sonuç akışından kabul edilen tamamlanmış kayıt: 0
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 3
- Toplam kabul edilen tamamlanmış kayıt: 3
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 3
- Başlama zamanı geçmiş bekleyen tahmin: 145
- Sağlayıcıdan alınan ham kayıt: 1000
- Tamamlanmış sonuç olarak kabul edilen: 3
- Tahminle eşleşen maç: 3
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 142
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 142

### Football
- Başlamış bekleyen tahmin: 89
- Ham sonuç kaydı: 500
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 500
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 3
- Toplam kabul edilen tamamlanmış sonuç: 3
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 3
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 3
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 86
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 86
- Bu sporda yeni sonuçlandırılan tahmin: 3
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 47
- Detay aramasıyla doğrulanan: 3
- Tamamlanmamış/geçersiz detay yanıtı: 25
- Maç kimliği uyuşmazlığı: 6
- Detay isteği hatası: 6
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 2
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hyzgwwq86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e4fc8147b089dcacc361f36d3630796de92c62688081364fae2073b023764484", "provider_away": "Al Khor SC", "provider_competition": "Qatar League 2", "provider_home": "Al Bidda SC", "provider_id": "4wyrn4hyzgwwq86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-21T15:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "dj2ryohlwy8jq1z", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "fe08fec9cab2318fce3f7b64de06bf88119310ce8310e1d90dd6d707842f930c", "provider_away": "Fulham U21", "provider_competition": "English U21 Premier League", "provider_home": "Sunderland U21", "provider_id": "dj2ryohlwy8jq1z", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-21T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"lookup_candidate": "6ypq3nhk69zomd7", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "5bd1e71a363f13ad82d680f3d43a0957c06e3f12f2c80985f176c9cdce9d0c8a", "result_event": {"away": "Saint Eloi Lupopo", "away_slug": "saint-eloi-lupopo", "competition": "DR Congo Vodacom Ligue 1", "competition_slug": "dr-congo-vodacom-ligue-1", "home": "Malole", "home_slug": "malole", "kickoff": "2026-12-22T11:00:00+00:00", "provider_match_id": "6ypq3nhk69zomd7"}}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 56
- Ham sonuç kaydı: 500
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 500
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 0
- Toplam kabul edilen tamamlanmış sonuç: 0
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 0
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 0
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 56
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 56
- Bu sporda yeni sonuçlandırılan tahmin: 0
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 16
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 39
- Maç kimliği uyuşmazlığı: 1
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4jwq25tz24jnq0v", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "606b788d0e6870dcbd5d4d0f91e929ee14950705899cf49bd03bdc0b49504cc4", "provider_away": "Zwolle", "provider_competition": "BNXT", "provider_home": "Feyenoord Basketbal Rotterdam", "provider_id": "4jwq25tz24jnq0v", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "23xmv1tp5opxmg8", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "f83daa591b608e0f7cb3193c6e84e2601b87df8df92c0233d292a7bd9907a0c5", "provider_away": "Costa Masnaga Women", "provider_competition": "Italian Lega Basket Serie A Women", "provider_home": "Famila Wuber Schio Women", "provider_id": "23xmv1tp5opxmg8", "provider_time": "2027-01-20T17:00:00+00:00", "status": "upcoming", "status_text": "To be determined"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "provider_away": "Killester Dublin", "provider_competition": "Basketball Ireland", "provider_home": "Eanna", "provider_id": "pxwrx5tx4z19qyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "x7lm73t36ogzr2w", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "33fe0e676bfd48d26435620ef89b18aa61c439fee7726a3be6db18fde14f5864", "provider_away": "Spirou Charleroi", "provider_competition": "BNXT", "provider_home": "Kangoeroes Mechelen", "provider_id": "x7lm73t36ogzr2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "vjxm8xt5185kq6o", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "124c1183d287330040c9453761a55e277c4bd81cb07d1ce69c3b8b8cf5d08b49", "provider_away": "Bord Gais Neptune Co", "provider_competition": "Basketball Ireland", "provider_home": "Sligo", "provider_id": "vjxm8xt5185kq6o", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "To be determined"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 899
- Pazar gözlemi: 13378
- Brier: 0.16876791960070034
- Log-loss: 0.4921709974686204
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7390491852294813
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- Öğrenme kontrol noktası: NO_NEW_SETTLED_BATCH
- 10 tahminlik erken uyarı penceresi hazır: True
- Aktif doğrulanmış pazar kalibratörü: 10
- Bu kontrol noktasında doğrulanarak terfi eden kalibratör: 0
- Kalibrasyon şartı: en az 30 eğitim + 30 kronolojik holdout maçı ve holdout log-loss iyileşmesi en az 0.005.

### 30/50/75/100 sonuçlandırılmış maç kontrol noktaları
- 30 maç: Brier=0.2216926639141012 | log-loss=0.6367007450256256 | doğruluk=0.6462264150943396 | pazar gözlemi=424
- 50 maç: Brier=0.2406141064456498 | log-loss=0.6811462572178946 | doğruluk=0.6051136363636364 | pazar gözlemi=704
- 75 maç: Brier=0.22430747878474966 | log-loss=0.6416237650793503 | doğruluk=0.6432637571157496 | pazar gözlemi=1054
- 100 maç: Brier=0.21880214074977455 | log-loss=0.6296663757804348 | doğruluk=0.6509971509971509 | pazar gözlemi=1404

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
