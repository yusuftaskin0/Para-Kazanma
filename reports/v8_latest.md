# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-23T17:09:36.337694+00:00
- Futbol fikstürü: 656
- Basketbol fikstürü: 192
- Analize uygun maç: 831
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-23T17:08:20.835682+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 8
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 8
- Zaten kayıtlı olduğu için atlanan: 823
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Rapora dahil simülasyon kanıtı toplamı (önceden kayıtlı ve güncel kanıt; yeni çalıştırılan tekrar sayısı değildir): Monte Carlo=415500000, Stres testi=207750000, Bootstrap=41550000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 8

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 831
- BELOW_MINIMUM_CONFIDENCE: 12
- NO_POSITIVE_EXPECTED_VALUE: 2
- ODDS_REQUIRED: 812
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 5
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 26/839 fikstür fiyatlandı; 126 etkinlik döndü; 26 tam kimlik eşleşmesi; 98 MBS=1 olmadığı için atlandı; 28 MBS=1 etkinlikten 26 tam kimlik eşleşmesi; 20 iddaa kaynaklı ek fikstür oluşturuldu; 44 SportScore takım araması; 0 arama bütçesi nedeniyle atlanan takım sorgusu; 42 takım slug eşleşmesi bulundu; 2 takım araması slug bulamadı; 0 ev sahibi ve 2 deplasman slug'ı bulunamadı; slug bulunamayan takım örnekleri: [{'sport': 'basketball', 'query': 'Olimp Ljubljana', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'basketball', 'query': 'Körfez Basket', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}]; slug araması başarısız etkinlik örnekleri: [{'event_id': '3400919', 'sport': 'basketball', 'home': 'Le Mans', 'away': 'Olimp Ljubljana', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3400903', 'sport': 'basketball', 'home': 'KB Bashkimi', 'away': 'Körfez Basket', 'home_slug_found': True, 'away_slug_found': False}]; arama hataları: []; 2 gerçek takım adı uyuşmazlığı; 0 etkinlikte aynı saatte SportScore fikstürü yok; 0 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 32 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: [{'event_id': '3400919', 'iddaa_home': 'Le Mans', 'iddaa_away': 'Olimp Ljubljana', 'iddaa_competition': 'Eurocup', 'kickoff_utc': '2026-12-23T19:00:00+00:00', 'same_time_fixture_candidate_count': 12, 'same_time_fixture_candidates': [{'home': 'Crvena Zvezda Belgrade', 'away': 'Baskonia Vitoria', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Zlatibor', 'away': 'KK Cedevita Junior', 'competition': 'Adriatic Basketball D2', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Asseco Arka Gdynia', 'away': 'Artego Bydgoszcz', 'competition': 'Polska Liga Koszykowk', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Eiffeltowers Den Bosch', 'away': 'Leiden', 'competition': 'BNXT', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Cholet', 'away': 'Hapoel Holon', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Robert Morris Colonials', 'away': 'Ohio Bobcats', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Limoges', 'away': 'Gravelines-Dunkerque', 'competition': 'Ligue Nationale de Basket Pro A', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Manchester Basketball', 'away': 'Valmiera', 'competition': 'FIBA Europe Cup', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'RASTA Vechta', 'away': 'Subotica Spartak', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Maccabi Tel Aviv', 'away': 'Anadolu Efes Istanbul', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'reyer venezia', 'away': 'maxima roma', 'competition': 'Eurocup'}]}, {'event_id': '3400903', 'iddaa_home': 'KB Bashkimi', 'iddaa_away': 'Körfez Basket', 'iddaa_competition': 'Europe Kupası', 'kickoff_utc': '2026-12-23T18:00:00+00:00', 'same_time_fixture_candidate_count': 5, 'same_time_fixture_candidates': [{'home': 'Zalgiris Kaunas', 'away': 'Valencia', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Wagner Seahawks', 'away': 'NJIT Highlanders', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Ratiopharm Ulm', 'away': 'PAOK B.C.', 'competition': 'EuroCup Basketball', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Wilki Morskie Szczecin', 'away': 'KK Parnu', 'competition': 'FIBA Europe Cup', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'ratiopharm ulm', 'away': 'paok', 'competition': 'Eurocup', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Wilki Morskie Szczecin', 'away': 'KK Parnu', 'competition': 'FIBA Europe Cup'}]}]; Ayrıntılı, yapılandırılmış eşleşme teşhisi: reports/iddaa_matching_latest.json. eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball D2', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-16 → 2026-12-23
- Sonuç akışından kabul edilen tamamlanmış kayıt: 5
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 3
- Toplam kabul edilen tamamlanmış kayıt: 8
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 8
- Başlama zamanı geçmiş bekleyen tahmin: 158
- Sağlayıcıdan alınan ham kayıt: 1033
- Tamamlanmış sonuç olarak kabul edilen: 8
- Tahminle eşleşen maç: 8
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 150
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 150

### Football
- Başlamış bekleyen tahmin: 91
- Ham sonuç kaydı: 508
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 508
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
- Sonucu bulunmayan geçmiş tahmin: 91
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 91
- Bu sporda yeni sonuçlandırılan tahmin: 0
- Detay araması denemesi: 36
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 69
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 15
- Maç kimliği uyuşmazlığı: 5
- Detay isteği hatası: 16
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 2
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "23xmvkhyol27qg8", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "6305d25f835da6c25b5ebe10db95a3de8cc21c6f4ad1c81039c7aaca52f789b0", "provider_away": "Um Alhassam", "provider_competition": "Bahrain Division 2", "provider_home": "Busaiteen", "provider_id": "23xmvkhyol27qg8", "provider_time": "2026-12-23T16:30:00+00:00", "status": "live", "status_text": "1st half"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "zp5rzgh37ddyq82", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "84b3628a58fb6b53f71ec198b8ee396bc65239952e8ea1626e08e7546207538a", "provider_away": "Al-Hala", "provider_competition": "Bahrain Division 2", "provider_home": "Etehad Alreef", "provider_id": "zp5rzgh37ddyq82", "provider_time": "2026-12-23T16:00:00+00:00", "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "1l4rjnhn1dd6m7v", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "a127ae1d95d3cbcea141948ce3a403657b67d9e6fb37167c999c508ab23d40ea", "provider_away": "Al-Shabbab", "provider_competition": "Bahrain Division 2", "provider_home": "Al-Tadhmon", "provider_id": "1l4rjnhn1dd6m7v", "provider_time": "2026-12-23T16:00:00+00:00", "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "3glrw7h41eo6qdy", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "0684f144b03a21827ff6947dd26d0d6d31868d6af623fe4948db5621875e4ce8", "provider_away": "AS Douanes Nouakchott", "provider_competition": "Mauritania Ligue 1", "provider_home": "AS Armee", "provider_id": "3glrw7h41eo6qdy", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-21T16:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "ednm9wh598gwryo", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "1040c0b4fe11f07ac387b910376840efdcaabafe068c5e3adcda63a6c7769897", "provider_away": "AS Stade Mandji", "provider_competition": "Gabon Championnat D1", "provider_home": "Vautour", "provider_id": "ednm9wh598gwryo", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-23T14:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 67
- Ham sonuç kaydı: 525
- Bekleyen tahminlerle kesin eşleşen ham aday: 10
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 515
- Sonuç akışında kabul edilen tamamlanmış sonuç: 5
- Detay sorgusuyla eklenen tamamlanmış sonuç: 3
- Toplam kabul edilen tamamlanmış sonuç: 8
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 8
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 8
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 59
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 59
- Bu sporda yeni sonuçlandırılan tahmin: 8
- Detay araması denemesi: 31
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 38
- Detay aramasıyla doğrulanan: 3
- Tamamlanmamış/geçersiz detay yanıtı: 27
- Maç kimliği uyuşmazlığı: 1
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 4
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "y39mp4t0l3gemoj", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ba21c9b167dafdd399d1847a2b20f418694f3c68ab1788768ab09494016b88b1", "provider_away": "Generali Okapi Aalstar", "provider_competition": "BNXT", "provider_home": "Kortrijk", "provider_id": "y39mp4t0l3gemoj", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-20T14:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "y0or5gtzppvlqwz", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e8ec8cd3a7c836f7e8df75643433e9dce4205b0a3abf4c956fc96535c7046e7", "provider_away": "Komotini", "provider_competition": "Greece A2", "provider_home": "AE Psyhiko Athens", "provider_id": "y0or5gtzppvlqwz", "provider_scores": {"away": "67", "home": "69"}, "provider_time": "2026-12-23T15:00:00+00:00", "score_keys": [], "status": "live", "status_text": "4th quarter"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergytl11gxr8k", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "130ae841327b50339c19f24c82dfd80bbdd625cee06020769c97ab9c70bb7b64", "provider_away": "Anagennisi", "provider_competition": "Greece A2", "provider_home": "Peiramatiko Machites", "provider_id": "l5ergytl11gxr8k", "provider_scores": {"away": "81", "home": "86"}, "provider_time": "2026-12-23T15:00:00+00:00", "score_keys": [], "status": "live", "status_text": "4th quarter"}
- Detay araması örneği: {"lookup_candidate": "vjxm8xt51zj3q6o", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "553bb38adae16ec01c084d0954efbc3352d8f7715cbfc2bd2608470d8d063362", "result_event": {"away": "Proteas Voulas", "away_slug": "proteas-voulas", "competition": "Greece A2", "competition_slug": "greece-a2", "home": "Panerythraikos", "home_slug": "panerythraikos", "kickoff": "2026-12-23T15:00:00+00:00", "provider_match_id": "vjxm8xt51zj3q6o"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "2y8m4ptwokz8ml0", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "a3c2e2f32715ab58acdacdb2e1a734e316de4c94716fef04bbdc70f5a018476f", "provider_away": "Sofadon", "provider_competition": "Greece A2", "provider_home": "NE Megaridas", "provider_id": "2y8m4ptwokz8ml0", "provider_scores": {"away": "59", "home": "60"}, "provider_time": "2026-12-23T15:00:00+00:00", "score_keys": [], "status": "live", "status_text": "4th quarter"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 927
- Pazar gözlemi: 13794
- Brier: 0.16925567141139877
- Log-loss: 0.49366432748503064
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7385819921705089
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- Ayrıntılı lig/pazar arşivi: 726/3688 grup saklandı; 2962 grup 5 gözlem eşiğinin altında olduğu için ayrıntıdan çıkarıldı. Genel performans puanları tüm gözlemleri içerir.

### Maç sonucu tahmini güvenilirliği (maç başına tek kayıt)
- Tam ve doğrulanmış kazanan dağılımı olan maç: 927
- Kazanan yönü doğruluğu: 59.3%
- Kazanan yönü doğruluğu %95 Wilson aralığı: 56.1%–62.4%
- Ortalama en yüksek model olasılığı: 55.6%
- Çok sınıflı Brier (sınıf başına ortalama): 0.19569978659797732
- Kazanan sonucu log-loss: 0.8051767686734171
- Not: Bu ölçüm maç başına tek sonuç yönünü sayar; pazar doğruluğu veya bahis getirisi değildir.
- Football: n=519 | doğruluk=52.0% | %95 aralık=47.7%–56.3%
- Basketball: n=408 | doğruluk=68.6% | %95 aralık=64.0%–72.9%
- Model güveni >= 70%: n=129 | isabet=88.4% | %95 Wilson=81.7%–92.8%
  - Football >= 70%: n=26 | isabet=84.6%
  - Basketball >= 70%: n=103 | isabet=89.3%
- Model güveni >= 80%: n=50 | isabet=100.0% | %95 Wilson=92.9%–100.0%
  - Football >= 80%: n=8 | isabet=100.0%
  - Basketball >= 80%: n=42 | isabet=100.0%
- Öğrenme kontrol noktası: RECORDED
- 10 tahminlik erken uyarı penceresi hazır: True
- Aktif doğrulanmış pazar kalibratörü: 13
- Bu kontrol noktasında doğrulanarak terfi eden kalibratör: 5
- Kalibre edilen pazarlar: basketball-normal-1.0|home_margin_over_10_5, basketball-normal-1.0|home_margin_over_3_5, basketball-normal-1.0|home_margin_over_5_5, football-poisson-1.0|over_2_5, football-poisson-1.0|over_3_5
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
- Veri kalitesi ve 1X2 tahmini bulunan maç: 831
- Model olasılığı en az 70% olan sonuç: 70
- Model + MC + stres + bootstrap %95 alt sınır kapısını geçen sonuç: 14
- Önizleme: %70 model ve tüm simülasyon kapılarını geçen 14 sonuçtan ilk 6 tanesi gösteriliyor.
- FUTBOL | Waterhouse FC - Humble Lions: **Waterhouse FC kazanır** | model=86.0% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T16:42:44.708747+00:00
- FUTBOL | Hualien Women - Kaohsiung Attackers Women: **Kaohsiung Attackers Women kazanır** | model=85.8% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-19T17:58:50.979099+00:00
- BASKETBOL | Sichuan Jinqiang Blue Whales - Beijing Shougang Ducks: **Beijing Shougang Ducks kazanır** | model=84.4% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-21T02:05:55.736464+00:00
- BASKETBOL | Unifacisa - Fortaleza B. C.: **Unifacisa kazanır** | model=82.6% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-21T02:05:55.736464+00:00
- BASKETBOL | Kentucky Wildcats - Gardner-Webb Runnin' Bulldogs: **Kentucky Wildcats kazanır** | model=83.9% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-21T02:05:55.736464+00:00
- BASKETBOL | Ole Miss Rebels - Jackson State Tigers: **Ole Miss Rebels kazanır** | model=95.3% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-21T02:05:55.736464+00:00
- Tam maç listesi ve ayrıntılı olasılıklar: reports/v8_matches_latest.md
