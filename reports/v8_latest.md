# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-23T18:53:58.156931+00:00
- Futbol fikstürü: 649
- Basketbol fikstürü: 180
- Analize uygun maç: 812
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-23T18:48:31.524274+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 6
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 172
- Zaten kayıtlı olduğu için atlanan: 640
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Rapora dahil simülasyon kanıtı toplamı (önceden kayıtlı ve güncel kanıt; yeni çalıştırılan tekrar sayısı değildir): Monte Carlo=406000000, Stres testi=203000000, Bootstrap=40600000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 0

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 812
- BELOW_MINIMUM_CONFIDENCE: 16
- ODDS_REQUIRED: 796
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 22/818 fikstür fiyatlandı; 104 etkinlik döndü; 22 tam kimlik eşleşmesi; 81 MBS=1 olmadığı için atlandı; 23 MBS=1 etkinlikten 22 tam kimlik eşleşmesi; 19 iddaa kaynaklı ek fikstür oluşturuldu; 40 SportScore takım araması; 0 arama bütçesi nedeniyle atlanan takım sorgusu; 39 takım slug eşleşmesi bulundu; 1 takım araması slug bulamadı; 0 ev sahibi ve 1 deplasman slug'ı bulunamadı; slug bulunamayan takım örnekleri: [{'sport': 'basketball', 'query': 'Olimp Ljubljana', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}]; slug araması başarısız etkinlik örnekleri: [{'event_id': '3400919', 'sport': 'basketball', 'home': 'Le Mans', 'away': 'Olimp Ljubljana', 'home_slug_found': True, 'away_slug_found': False}]; arama hataları: []; 1 gerçek takım adı uyuşmazlığı; 0 etkinlikte aynı saatte SportScore fikstürü yok; 0 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 30 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: [{'event_id': '3400919', 'iddaa_home': 'Le Mans', 'iddaa_away': 'Olimp Ljubljana', 'iddaa_competition': 'Eurocup', 'kickoff_utc': '2026-12-23T19:00:00+00:00', 'same_time_fixture_candidate_count': 12, 'same_time_fixture_candidates': [{'home': 'Crvena Zvezda Belgrade', 'away': 'Baskonia Vitoria', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Zlatibor', 'away': 'KK Cedevita Junior', 'competition': 'Adriatic Basketball D2', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Asseco Arka Gdynia', 'away': 'Artego Bydgoszcz', 'competition': 'Polska Liga Koszykowk', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Eiffeltowers Den Bosch', 'away': 'Leiden', 'competition': 'BNXT', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Cholet', 'away': 'Hapoel Holon', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Robert Morris Colonials', 'away': 'Ohio Bobcats', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Limoges', 'away': 'Gravelines-Dunkerque', 'competition': 'Ligue Nationale de Basket Pro A', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Manchester Basketball', 'away': 'Valmiera', 'competition': 'FIBA Europe Cup', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'RASTA Vechta', 'away': 'Subotica Spartak', 'competition': 'Basketball Champions League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Maccabi Tel Aviv', 'away': 'Anadolu Efes Istanbul', 'competition': 'EuroLeague', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'reyer venezia', 'away': 'maxima roma', 'competition': 'Eurocup'}]}]; Ayrıntılı, yapılandırılmış eşleşme teşhisi: reports/iddaa_matching_latest.json. eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball D2', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-16 → 2026-12-23
- Sonuç akışından kabul edilen tamamlanmış kayıt: 0
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 0
- Toplam kabul edilen tamamlanmış kayıt: 0
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 0
- Başlama zamanı geçmiş bekleyen tahmin: 167
- Sağlayıcıdan alınan ham kayıt: 1032
- Tamamlanmış sonuç olarak kabul edilen: 0
- Tahminle eşleşen maç: 0
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 167
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 167

### Football
- Başlamış bekleyen tahmin: 99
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
- Sonucu bulunmayan geçmiş tahmin: 99
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 99
- Bu sporda yeni sonuçlandırılan tahmin: 0
- Detay araması denemesi: 35
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 77
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 13
- Maç kimliği uyuşmazlığı: 7
- Detay isteği hatası: 15
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 2
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "zp5rzgh37ddyq82", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "84b3628a58fb6b53f71ec198b8ee396bc65239952e8ea1626e08e7546207538a", "provider_away": "Al-Hala", "provider_competition": "Bahrain Division 2", "provider_home": "Etehad Alreef", "provider_id": "zp5rzgh37ddyq82", "provider_time": "2026-12-23T16:00:00+00:00", "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "1l4rjnhn1dd6m7v", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "a127ae1d95d3cbcea141948ce3a403657b67d9e6fb37167c999c508ab23d40ea", "provider_away": "Al-Shabbab", "provider_competition": "Bahrain Division 2", "provider_home": "Al-Tadhmon", "provider_id": "1l4rjnhn1dd6m7v", "provider_time": "2026-12-23T16:00:00+00:00", "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "y0or5jh8pogeqwz", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "1780f74f48af13beb6f1fa661068d8e7f372598ad40e10403f20e81a66e43d27", "provider_away": "Chippa United", "provider_competition": "South Africa Premier Soccer League", "provider_home": "Durban City FC", "provider_id": "y0or5jh8pogeqwz", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-23T17:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"lookup_candidate": "l7oqdehgwkoyr51", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "6b65df38bea2a505321792b09db78bfcb641f7dc35e722f81a61fde62f69cf4e", "result_event": {"away": "KS Elbasani", "away_slug": "ks-elbasani", "competition": "Albanian Super league", "competition_slug": "albanian-super-league", "home": "Partizani Tirana", "home_slug": "partizani-tirana", "kickoff": "2026-12-23T12:30:00+00:00", "provider_match_id": "l7oqdehgwkoyr51"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "3glrw7h41eo6qdy", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "0684f144b03a21827ff6947dd26d0d6d31868d6af623fe4948db5621875e4ce8", "provider_away": "AS Douanes Nouakchott", "provider_competition": "Mauritania Ligue 1", "provider_home": "AS Armee", "provider_id": "3glrw7h41eo6qdy", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-21T16:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 68
- Ham sonuç kaydı: 524
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 524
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
- Sonucu bulunmayan geçmiş tahmin: 68
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 68
- Bu sporda yeni sonuçlandırılan tahmin: 0
- Detay araması denemesi: 38
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 44
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 35
- Maç kimliği uyuşmazlığı: 3
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 4
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "2y8m4ptwooo9ml0", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e2efe0ad3f1f26b55da4c683219918f3e0dfe005b580748c8ea8b060cc4398ba", "provider_away": "Wolmirstedt", "provider_competition": "2.Basketball Bundesliga ProA", "provider_home": "PS Karlsruhe", "provider_id": "2y8m4ptwooo9ml0", "provider_scores": {"away": "23", "home": "28"}, "provider_time": "2026-12-23T18:30:00+00:00", "score_keys": [], "status": "live", "status_text": "2nd quarter"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "3glrwyt38vo0qdy", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce01044f2434f03d5f7d307eb01883ac75bad40b0cdbe72e9a378303c89ba765", "provider_away": "Baskets Koblenz", "provider_competition": "2.Basketball Bundesliga ProA", "provider_home": "HAKRO Merlins Crailsheim", "provider_id": "3glrwyt38vo0qdy", "provider_scores": {"away": "13", "home": "21"}, "provider_time": "2026-12-23T18:30:00+00:00", "score_keys": [], "status": "live", "status_text": "1st quarter"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "euro-nickel-vs-kk-kumanovo-2009", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "41914c01130acd4c55153b8c2543e1e6adee01578c88c7e612f72c52c70c3cb9", "provider_away": "Euro Nickel", "provider_competition": "Macedonian First League", "provider_home": "KK Kumanovo 2009", "provider_id": "k82re8t073nxrep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-20T16:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82re8t073nxrep", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "41914c01130acd4c55153b8c2543e1e6adee01578c88c7e612f72c52c70c3cb9", "provider_away": "Euro Nickel", "provider_competition": "Macedonian First League", "provider_home": "KK Kumanovo 2009", "provider_id": "k82re8t073nxrep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-20T16:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "kk-tft-skopje-vs-mzt-skopje", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "999cf22e9830bad2cd56bd75a9a086ed663d6a46ff92b976327662aab87cbf8f", "provider_away": "MZT Skopje", "provider_competition": "Macedonian First League", "provider_home": "KK TFT Skopje", "provider_id": "x7lm73t319x7r2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-20T16:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 936
- Pazar gözlemi: 13926
- Brier: 0.16932846041279445
- Log-loss: 0.4938064827748038
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7384029872181531
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- Ayrıntılı lig/pazar arşivi: 756/3716 grup saklandı; 2960 grup 5 gözlem eşiğinin altında olduğu için ayrıntıdan çıkarıldı. Genel performans puanları tüm gözlemleri içerir.

### Maç sonucu tahmini güvenilirliği (maç başına tek kayıt)
- Tam ve doğrulanmış kazanan dağılımı olan maç: 936
- Kazanan yönü doğruluğu: 59.3%
- Kazanan yönü doğruluğu %95 Wilson aralığı: 56.1%–62.4%
- Ortalama en yüksek model olasılığı: 55.6%
- Çok sınıflı Brier (sınıf başına ortalama): 0.1955917538794168
- Kazanan sonucu log-loss: 0.8048614458383772
- Not: Bu ölçüm maç başına tek sonuç yönünü sayar; pazar doğruluğu veya bahis getirisi değildir.
- Football: n=525 | doğruluk=52.0% | %95 aralık=47.7%–56.2%
- Basketball: n=411 | doğruluk=68.6% | %95 aralık=64.0%–72.9%
- Model güveni >= 70%: n=129 | isabet=88.4% | %95 Wilson=81.7%–92.8%
  - Football >= 70%: n=26 | isabet=84.6%
  - Basketball >= 70%: n=103 | isabet=89.3%
- Model güveni >= 80%: n=50 | isabet=100.0% | %95 Wilson=92.9%–100.0%
  - Football >= 80%: n=8 | isabet=100.0%
  - Basketball >= 80%: n=42 | isabet=100.0%
- Öğrenme kontrol noktası: NO_NEW_SETTLED_BATCH
- 10 tahminlik erken uyarı penceresi hazır: True
- Aktif doğrulanmış pazar kalibratörü: 13
- Bu kontrol noktasında doğrulanarak terfi eden kalibratör: 0
- Kalibrasyon şartı: en az 30 eğitim + 30 kronolojik holdout maçı ve holdout log-loss iyileşmesi en az 0.005.

### 30/50/75/100 sonuçlandırılmış maç kontrol noktaları
- 30 maç: Brier=0.2216926639141012 | log-loss=0.6367007450256256 | doğruluk=0.6462264150943396 | pazar gözlemi=424
- 50 maç: Brier=0.2406141064456498 | log-loss=0.6811462572178946 | doğruluk=0.6051136363636364 | pazar gözlemi=704
- 75 maç: Brier=0.22430747878474966 | log-loss=0.6416237650793503 | doğruluk=0.6432637571157496 | pazar gözlemi=1054
- 100 maç: Brier=0.21880214074977455 | log-loss=0.6296663757804348 | doğruluk=0.6509971509971509 | pazar gözlemi=1404

### Lig ve bahis pazarı kanıtı (gerçekleşmiş sonuçlar)
- Ölçülen lig/pazar grubu: 3716
- Kronolojik holdout'ta temel oranı geçen grup: 6
- Pozitif ROI için %95 bootstrap alt sınırı sıfırın üzerinde olan grup: 0
- Tahmin holdout şartı: 30 eğitim + 30 sonraki maç.
- Gerçek bahis ROI şartı: en az 30 sonuçlanmış, tüm kapılardan geçmiş bahis.
- Basketball lig/pazar ayrıntısı:
  - NCAA Division I Men's Basketball | away_win | model=basketball-normal-1.0 | maç n=210 | Brier=0.1752 | log-loss=0.5270 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_10_5 | model=basketball-normal-1.0 | maç n=210 | Brier=0.1748 | log-loss=0.5298 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_3_5 | model=basketball-normal-1.0 | maç n=210 | Brier=0.1890 | log-loss=0.5610 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_5_5 | model=basketball-normal-1.0 | maç n=210 | Brier=0.1937 | log-loss=0.5721 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_minus_10_5 | model=basketball-normal-1.0 | maç n=210 | Brier=0.1043 | log-loss=0.3481 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_minus_3_5 | model=basketball-normal-1.0 | maç n=210 | Brier=0.1578 | log-loss=0.4831 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_minus_5_5 | model=basketball-normal-1.0 | maç n=210 | Brier=0.1368 | log-loss=0.4313 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_win | model=basketball-normal-1.0 | maç n=210 | Brier=0.1752 | log-loss=0.5270 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | over_210_5 | model=basketball-normal-1.0 | maç n=187 | Brier=0.0000 | log-loss=0.0016 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | over_220_5 | model=basketball-normal-1.0 | maç n=187 | Brier=0.0000 | log-loss=0.0004 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
- Football lig/pazar ayrıntısı:
  - Tunisian Professional League 2 | away_win | model=football-poisson-1.0 | maç n=14 | Brier=0.1611 | log-loss=0.5040 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | btts_no | model=football-poisson-1.0 | maç n=14 | Brier=0.2531 | log-loss=0.6997 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | btts_yes | model=football-poisson-1.0 | maç n=14 | Brier=0.2531 | log-loss=0.6997 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | double_chance_12 | model=football-poisson-1.0 | maç n=14 | Brier=0.3263 | log-loss=0.8607 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | double_chance_1x | model=football-poisson-1.0 | maç n=14 | Brier=0.1611 | log-loss=0.5040 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | double_chance_x2 | model=football-poisson-1.0 | maç n=14 | Brier=0.1717 | log-loss=0.5289 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | draw | model=football-poisson-1.0 | maç n=14 | Brier=0.3263 | log-loss=0.8607 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | home_win | model=football-poisson-1.0 | maç n=14 | Brier=0.1717 | log-loss=0.5289 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | over_1_5 | model=football-poisson-1.0 | maç n=14 | Brier=0.2171 | log-loss=0.6252 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | over_2_5 | model=football-poisson-1.0 | maç n=14 | Brier=0.2122 | log-loss=0.6146 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
- Model sürümleri birbirinden ayrı ölçülür; 'HOLDOUT_BEATS_TRAIN_BASELINE' tahmin kalitesi sinyalidir, gerçek bahis kârlılığı değildir. 'POSITIVE_ROI_CONFIDENCE_INTERVAL' yalnızca doğrulanmış bahis sonuçları için raporlanır. ROI brüt 1 birim sabit bahis varsayımıdır; komisyon hariçtir.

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
- Veri kalitesi ve 1X2 tahmini bulunan maç: 812
- Model olasılığı en az 70% olan sonuç: 68
- Model + MC + stres + bootstrap %95 alt sınır kapısını geçen sonuç: 6
- Önizleme: %70 model ve tüm simülasyon kapılarını geçen 6 sonuçtan ilk 6 tanesi gösteriliyor.
- FUTBOL | Waterhouse FC - Humble Lions: **Waterhouse FC kazanır** | model=86.0% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T16:42:44.708747+00:00
- FUTBOL | Hualien Women - Kaohsiung Attackers Women: **Kaohsiung Attackers Women kazanır** | model=85.8% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-19T17:58:50.979099+00:00
- BASKETBOL | Ole Miss Rebels - Jackson State Tigers: **Ole Miss Rebels kazanır** | model=96.2% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI
- BASKETBOL | Texas Tech Red Raiders - Mississippi Valley State Delta Devils: **Texas Tech Red Raiders kazanır** | model=91.6% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI
- BASKETBOL | Baylor Bears - Mississippi Valley State Delta Devils: **Baylor Bears kazanır** | model=92.9% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI
- BASKETBOL | Texas A&M Aggies - Prairie View A&M Panthers: **Texas A&M Aggies kazanır** | model=94.4% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI
- Tam maç listesi ve ayrıntılı olasılıklar: reports/v8_matches_latest.md
