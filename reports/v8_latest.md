# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-23T16:44:02.701904+00:00
- Futbol fikstürü: 650
- Basketbol fikstürü: 191
- Analize uygun maç: 833
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-23T16:42:35.192190+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 8
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 11
- Zaten kayıtlı olduğu için atlanan: 822
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=416500000, Stres testi=208250000, Bootstrap=41650000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 7

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 833
- BELOW_MINIMUM_CONFIDENCE: 13
- NO_POSITIVE_EXPECTED_VALUE: 2
- ODDS_REQUIRED: 813
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 5
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 29/841 fikstür fiyatlandı; 137 etkinlik döndü; 29 tam kimlik eşleşmesi; 106 MBS=1 olmadığı için atlandı; 31 MBS=1 etkinlikten 29 tam kimlik eşleşmesi; 23 iddaa kaynaklı ek fikstür oluşturuldu; 50 SportScore takım araması; 0 arama bütçesi nedeniyle atlanan takım sorgusu; 48 takım slug eşleşmesi bulundu; 2 takım araması slug bulamadı; 0 ev sahibi ve 2 deplasman slug'ı bulunamadı; slug bulunamayan takım örnekleri: [{'sport': 'basketball', 'query': 'Olimp Ljubljana', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'basketball', 'query': 'Körfez Basket', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}]; slug araması başarısız etkinlik örnekleri: [{'event_id': '3400919', 'sport': 'basketball', 'home': 'Le Mans', 'away': 'Olimp Ljubljana', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3400903', 'sport': 'basketball', 'home': 'KB Bashkimi', 'away': 'Körfez Basket', 'home_slug_found': True, 'away_slug_found': False}]; arama hataları: []; 2 gerçek takım adı uyuşmazlığı; 0 etkinlikte aynı saatte SportScore fikstürü yok; 0 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 34 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: [{'event_id': '3400919', 'iddaa_home': 'Le Mans', 'iddaa_away': 'Olimp Ljubljana', 'iddaa_competition': 'Eurocup', 'kickoff_utc': '2026-12-23T19:00:00+00:00', 'same_time_fixture_candidate_count': 11, 'same_time_fixture_candidates': [{'home': 'Crvena Zvezda Belgrade', 'away': 'Baskonia Vitoria', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Zlatibor', 'away': 'KK Cedevita Junior', 'competition': 'Adriatic Basketball D2', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Asseco Arka Gdynia', 'away': 'Artego Bydgoszcz', 'competition': 'Polska Liga Koszykowk', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Eiffeltowers Den Bosch', 'away': 'Leiden', 'competition': 'BNXT', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Cholet', 'away': 'Hapoel Holon', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Robert Morris Colonials', 'away': 'Ohio Bobcats', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Limoges', 'away': 'Gravelines-Dunkerque', 'competition': 'Ligue Nationale de Basket Pro A', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'RASTA Vechta', 'away': 'Subotica Spartak', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Maccabi Tel Aviv', 'away': 'Anadolu Efes Istanbul', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'maccabi tel aviv', 'away': 'anadolu efes', 'competition': 'Euroleague', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'reyer venezia', 'away': 'maxima roma', 'competition': 'Eurocup'}]}, {'event_id': '3400903', 'iddaa_home': 'KB Bashkimi', 'iddaa_away': 'Körfez Basket', 'iddaa_competition': 'Europe Kupası', 'kickoff_utc': '2026-12-23T18:00:00+00:00', 'same_time_fixture_candidate_count': 5, 'same_time_fixture_candidates': [{'home': 'Zalgiris Kaunas', 'away': 'Valencia', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Wagner Seahawks', 'away': 'NJIT Highlanders', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Ratiopharm Ulm', 'away': 'PAOK B.C.', 'competition': 'EuroCup Basketball', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Wilki Morskie Szczecin', 'away': 'KK Parnu', 'competition': 'FIBA Europe Cup', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'ratiopharm ulm', 'away': 'paok', 'competition': 'Eurocup', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Wilki Morskie Szczecin', 'away': 'KK Parnu', 'competition': 'FIBA Europe Cup'}]}]; Ayrıntılı, yapılandırılmış eşleşme teşhisi: reports/iddaa_matching_latest.json. eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball D2', "Adriatic Women's Basketball League", 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-16 → 2026-12-23
- Sonuç akışından kabul edilen tamamlanmış kayıt: 3
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 4
- Toplam kabul edilen tamamlanmış kayıt: 7
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 7
- Başlama zamanı geçmiş bekleyen tahmin: 149
- Sağlayıcıdan alınan ham kayıt: 1040
- Tamamlanmış sonuç olarak kabul edilen: 7
- Tahminle eşleşen maç: 7
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 142
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 142

### Football
- Başlamış bekleyen tahmin: 92
- Ham sonuç kaydı: 516
- Bekleyen tahminlerle kesin eşleşen ham aday: 6
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 510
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
- Sonucu bulunmayan geçmiş tahmin: 86
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 86
- Bu sporda yeni sonuçlandırılan tahmin: 6
- Detay araması denemesi: 20
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 67
- Detay aramasıyla doğrulanan: 3
- Tamamlanmamış/geçersiz detay yanıtı: 15
- Maç kimliği uyuşmazlığı: 2
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 2
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "y0or5jh94zzpqwz", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "323093981d28d25e929084c595c795e2d41a3649afa6ff6619a9ea5e799898e6", "provider_away": "Al-Karamah", "provider_competition": "Syrian Premier League", "provider_home": "Homs Al Fidaa SC", "provider_id": "y0or5jh94zzpqwz", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-23T13:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "n54qllh4eppoqvy", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8de5cdc9388c1b1443a2429f0913dcbb2af1aca87ecb5ebf7c96bf1b4f188558", "provider_away": "Al Ittihad (SYR)", "provider_competition": "Syrian Premier League", "provider_home": "Al-Shorta Damascus", "provider_id": "n54qllh4eppoqvy", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-23T13:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "23xmvkhyoppeqg8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "81008b4a41243c9cace237e44cd1573b39090cba1e9e10fafaee0a81530bde6f", "provider_away": "Al-Jaish Damascus", "provider_competition": "Syrian Premier League", "provider_home": "Al-Horiyah", "provider_id": "23xmvkhyoppeqg8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-23T13:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "zp5rzgh37668q82", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "74e2b23e53d4c530571025d513da0c0a463dc1e070a53e5ff21ecb61a1bcf8d2", "provider_away": "Al-Taliya", "provider_competition": "Syrian Premier League", "provider_home": "Al-Fotuwa SC", "provider_id": "zp5rzgh37668q82", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-23T13:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"lookup_candidate": "pxwrxlhl19k5ryk", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "fa3b2a544363c71cdaab0960611f2bb95ef2a48b1f2f82b1d0e2db5139fdf9d6", "result_event": {"away": "Al Gash SC Kassala", "away_slug": "al-gash-sc-kassala", "competition": "Sudanese Premier League", "competition_slug": "sudanese-premier-league", "home": "Al Merrikh Kh. El Girba", "home_slug": "al-merrikh-kh-el-girba", "kickoff": "2026-12-23T13:00:00+00:00", "provider_match_id": "pxwrxlhl19k5ryk"}}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 57
- Ham sonuç kaydı: 524
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 524
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 1
- Toplam kabul edilen tamamlanmış sonuç: 1
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 1
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 1
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 56
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 56
- Bu sporda yeni sonuçlandırılan tahmin: 1
- Detay araması denemesi: 24
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 36
- Detay aramasıyla doğrulanan: 1
- Tamamlanmamış/geçersiz detay yanıtı: 23
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 1
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4jwq25tz24jnq0v", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "606b788d0e6870dcbd5d4d0f91e929ee14950705899cf49bd03bdc0b49504cc4", "provider_away": "Zwolle", "provider_competition": "BNXT", "provider_home": "Feyenoord Basketbal Rotterdam", "provider_id": "4jwq25tz24jnq0v", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "23xmv1tp5opxmg8", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "f83daa591b608e0f7cb3193c6e84e2601b87df8df92c0233d292a7bd9907a0c5", "provider_away": "Costa Masnaga Women", "provider_competition": "Italian Lega Basket Serie A Women", "provider_home": "Famila Wuber Schio Women", "provider_id": "23xmv1tp5opxmg8", "provider_time": "2027-01-20T17:00:00+00:00", "status": "upcoming", "status_text": "To be determined"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "provider_away": "Killester Dublin", "provider_competition": "Basketball Ireland", "provider_home": "Eanna", "provider_id": "pxwrx5tx4z19qyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4gwjqyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "20f3005aa1ad6edeec08c92b31908a556549f3487104a513f5f90d9147f4088e", "provider_away": "Belgacom Liege Basket", "provider_competition": "BNXT", "provider_home": "Stella Artois Leuven Bears", "provider_id": "pxwrx5tx4gwjqyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "x7lm73t36ogzr2w", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "33fe0e676bfd48d26435620ef89b18aa61c439fee7726a3be6db18fde14f5864", "provider_away": "Spirou Charleroi", "provider_competition": "BNXT", "provider_home": "Kangoeroes Mechelen", "provider_id": "x7lm73t36ogzr2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 919
- Pazar gözlemi: 13666
- Brier: 0.16956060272215534
- Log-loss: 0.49435014276289074
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7376701302502561
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- Öğrenme kontrol noktası: NO_NEW_SETTLED_BATCH
- 10 tahminlik erken uyarı penceresi hazır: True
- Aktif doğrulanmış pazar kalibratörü: 12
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
- Hata kodu: HTTP_429

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.

## MAÇ SONUCU TAHMİNLERİ (1X2 — bahis önerisi değildir)
- Veri kalitesi ve 1X2 tahmini bulunan maç: 833
- Model olasılığı en az 70% olan sonuç: 70
- Model + MC + stres + bootstrap %95 alt sınır kapısını geçen sonuç: 14
- Önizleme: %70 model ve tüm simülasyon kapılarını geçen 14 sonuçtan ilk 6 tanesi gösteriliyor.
- FUTBOL | Waterhouse FC - Humble Lions: **Waterhouse FC kazanır** | model=86.0% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI
- FUTBOL | Hualien Women - Kaohsiung Attackers Women: **Kaohsiung Attackers Women kazanır** | model=85.8% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-19T17:58:50.979099+00:00
- BASKETBOL | Sichuan Jinqiang Blue Whales - Beijing Shougang Ducks: **Beijing Shougang Ducks kazanır** | model=84.4% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-21T02:05:55.736464+00:00
- BASKETBOL | Unifacisa - Fortaleza B. C.: **Unifacisa kazanır** | model=82.6% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-21T02:05:55.736464+00:00
- BASKETBOL | Kentucky Wildcats - Gardner-Webb Runnin' Bulldogs: **Kentucky Wildcats kazanır** | model=83.9% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-21T02:05:55.736464+00:00
- BASKETBOL | Ole Miss Rebels - Jackson State Tigers: **Ole Miss Rebels kazanır** | model=95.3% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-21T02:05:55.736464+00:00
- Tam maç listesi ve ayrıntılı olasılıklar: reports/v8_matches_latest.md
