# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-21T17:07:15.761625+00:00
- Futbol fikstürü: 685
- Basketbol fikstürü: 202
- Analize uygun maç: 16
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-21T17:13:20.058851+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 5
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 16
- Zaten kayıtlı olduğu için atlanan: 866
- Daha önce kaydedilmiş aynı maç/profil/model tahminlerinde simülasyonlar tekrar çalıştırılmaz.
- Simülasyon toplamları: Monte Carlo=8000000, Stres testi=4000000, Bootstrap=800000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 9

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 13/887 fikstür fiyatlandı; 262 etkinlik döndü; 13 tam kimlik eşleşmesi; 223 MBS=1 olmadığı için atlandı; 26 takım, 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 19 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: [{'event_id': '3392022', 'iddaa_home': 'Sporting Lizbon', 'iddaa_away': 'Estoril Praia', 'iddaa_competition': 'Portekiz Premier Lig', 'kickoff_utc': '2026-12-22T20:45:00+00:00', 'same_time_fixture_candidate_count': 0, 'same_time_fixture_candidates': [], 'same_competition_candidates': []}, {'event_id': '3489566', 'iddaa_home': 'Ahli Saudi', 'iddaa_away': 'AL Nassr', 'iddaa_competition': 'Suudi Arabistan Süper Kupa', 'kickoff_utc': '2026-12-23T16:00:00+00:00', 'same_time_fixture_candidate_count': 3, 'same_time_fixture_candidates': [{'home': 'Renaissance de Berkane', 'away': 'Wydad Temara', 'competition': 'The Botola Pro', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Al-Hussein SC (Irbid)', 'away': 'Shabab Al Ordon', 'competition': 'Jordan Premier League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Alanyaspor', 'away': 'Hekimoglu Trabzon', 'competition': 'Turkish Cup', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': []}, {'event_id': '3401184', 'iddaa_home': 'Minnesota', 'iddaa_away': 'Phoenix', 'iddaa_competition': 'ABD Amerika Basketbol Ligi', 'kickoff_utc': '2026-12-22T01:00:00+00:00', 'same_time_fixture_candidate_count': 7, 'same_time_fixture_candidates': [{'home': 'Kansas State Wildcats', 'away': 'Lindenwood Lions', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Oregon State Beavers', 'away': 'New Mexico Lobos', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Austin Peay Governors', 'away': 'Lipscomb Bisons', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Texas A&M-Corpus Christi Islanders', 'away': 'Stephen F. Austin Lumberjacks', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Texas Longhorns', 'away': 'Prairie View A&M Panthers', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'South Dakota State Jackrabbits', 'away': 'Green Bay Phoenix', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'North Carolina Tar Heels', 'away': 'The Citadel Bulldogs', 'competition': "NCAA Division I Men's Basketball", 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': []}]; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball Association League', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Angolan Girabola League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-14 → 2026-12-21
- Sonuç akışından kabul edilen tamamlanmış kayıt: 9
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 0
- Toplam kabul edilen tamamlanmış kayıt: 9
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 9
- Başlama zamanı geçmiş bekleyen tahmin: 69
- Sağlayıcıdan alınan ham kayıt: 564
- Tamamlanmış sonuç olarak kabul edilen: 9
- Tahminle eşleşen maç: 9
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 60
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 60

### Football
- Başlamış bekleyen tahmin: 41
- Ham sonuç kaydı: 297
- Bekleyen tahminlerle kesin eşleşen ham aday: 7
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 290
- Sonuç akışında kabul edilen tamamlanmış sonuç: 7
- Detay sorgusuyla eklenen tamamlanmış sonuç: 0
- Toplam kabul edilen tamamlanmış sonuç: 7
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 7
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 7
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 34
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 34
- Bu sporda yeni sonuçlandırılan tahmin: 7
- Detay araması denemesi: 41
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 34
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 7
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "provider_away": "Vitoria SC (W)", "provider_competition": "Portugal Campeonato Nacional Feminino", "provider_home": "Braga Women", "provider_id": "8yomo4hykg4xq0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 28
- Ham sonuç kaydı: 267
- Bekleyen tahminlerle kesin eşleşen ham aday: 2
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 265
- Sonuç akışında kabul edilen tamamlanmış sonuç: 2
- Detay sorgusuyla eklenen tamamlanmış sonuç: 0
- Toplam kabul edilen tamamlanmış sonuç: 2
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 2
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 2
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 26
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 26
- Bu sporda yeni sonuçlandırılan tahmin: 2
- Detay araması denemesi: 42
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 41
- Maç kimliği uyuşmazlığı: 1
- Detay isteği hatası: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4jwq25tz24jnq0v", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "606b788d0e6870dcbd5d4d0f91e929ee14950705899cf49bd03bdc0b49504cc4", "provider_away": "Zwolle", "provider_competition": "BNXT", "provider_home": "Feyenoord Basketbal Rotterdam", "provider_id": "4jwq25tz24jnq0v", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "23xmv1tp5opxmg8", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "f83daa591b608e0f7cb3193c6e84e2601b87df8df92c0233d292a7bd9907a0c5", "provider_away": "Costa Masnaga Women", "provider_competition": "Italian Lega Basket Serie A Women", "provider_home": "Famila Wuber Schio Women", "provider_id": "23xmv1tp5opxmg8", "provider_scores": {"away": null, "home": null}, "provider_time": "2027-01-20T17:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "To be determined"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "provider_away": "Killester Dublin", "provider_competition": "Basketball Ireland", "provider_home": "Eanna", "provider_id": "pxwrx5tx4z19qyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4gwjqyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "20f3005aa1ad6edeec08c92b31908a556549f3487104a513f5f90d9147f4088e", "provider_away": "Belgacom Liege Basket", "provider_competition": "BNXT", "provider_home": "Stella Artois Leuven Bears", "provider_id": "pxwrx5tx4gwjqyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "x7lm73t36ogzr2w", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "33fe0e676bfd48d26435620ef89b18aa61c439fee7726a3be6db18fde14f5864", "provider_away": "Spirou Charleroi", "provider_competition": "BNXT", "provider_home": "Kangoeroes Mechelen", "provider_id": "x7lm73t36ogzr2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 482
- Pazar gözlemi: 7152
- Brier: 0.17038807212665488
- Log-loss: 0.49353207558103634
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7308445190156599
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

İncelemiş olduğum **QUANTITATIVE RISK ENGINE V8.0** raporunun kritik ve nesnel değerlendirmesi aşağıdadır:

### Veri Kalitesi ve Eşik Uyumluluğu
- **Minimum Veri Kalitesi Eşiği:** Rapor genelinde zorunlu tutulan **80/100** eşiği, teknik olarak korunmuştur. Bu eşiğin altında kalan bazı maçlar (`Fluminense RJ Youth - Cruz Azul Jugend`, `Halaba Ketema - Gamo Chencha`, vb.) sistem tarafından *"VERİ KALİTESİ YETERSİZ"* kararıyla filtrelenmiştir.
- **Model Olasılığı Eşiği:** Belirlenen **70%** eşiği, rapordaki filtreleme mantığının temelini oluşturmaktadır.

### Fiyatlandırma ve Oran Durumu
- Rapor, oran snapshot'larının yüklendiğini, birebir maç kimliği ve pazar eşleşmesinin kullanıldığını, ayrıca Dino/iddaa.com fiyat paritesinin **DOĞRULANDIĞINI** açıkça belirtmektedir.
- Oran verisi kaynağı `iddaa.com:sportsbookv2` olarak kaydedilmiştir. Ancak, bazı maçlarda oran gereksinimi nedeniyle (`ODDS_REQUIRED`) bahis filtrelerinin `Pazar=None`, `Olasılık=None`, `Oran=None` ve `EV=None` şeklinde bırakıldığı görülmektedir.

### İstatistiksel Metrikler ve Doğrulama
- Raporun performans değerlendirmesi bölümünde, geçmiş tahminler üzerinden hesaplanan nesnel metrikler sunulmuştur:
  - **Toplam sonuçlandırılmış tahmin:** 482
  - **Pazar gözlemi:** 7152
  - **Brier Skoru:** 0.170388
  - **Log-loss:** 0.493532
  - **0.5 eşiğinde ikili pazar sınıflandırma doğruluğu:** %73.08

### Model Sınırlamaları ve Uyarılar
- Rapor, temel sürüme ait bazı kısıtlamaları model uyarıları olarak açıkça deklare etmiştir:
  - Gol oranları, takımların attığı goller ile rakibin yediği gol ortalamalarının eşit ağırlıklı birleşimiyle hesaplanmaktadır.
  - Lig ortalaması, xG (beklenen gol), kadro/sakatlık ve rakip gücü düzeltmeleri bu temel sürümde yer almamaktadır.
  - Poisson varsayımı ve 12 gol dağılım sınırı model belirsizliği taşımaktadır.

*Not: AI yorumları yalnızca açıklayıcı niteliktedir, istatistiksel doğrulama yerine geçmez ve hiçbir şekilde kazanç veya kâr garantisi sunmaz.*

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya Dino/iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
