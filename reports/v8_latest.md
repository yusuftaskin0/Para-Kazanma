# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-23T06:55:39.278042+00:00
- Futbol fikstürü: 647
- Basketbol fikstürü: 130
- Analize uygun maç: 36
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-23T06:54:23.865079+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 2
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 31
- Zaten kayıtlı olduğu için atlanan: 731
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=18000000, Stres testi=9000000, Bootstrap=1800000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 20

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 762
- BELOW_MINIMUM_CONFIDENCE: 1
- NO_POSITIVE_EXPECTED_VALUE: 4
- ODDS_REQUIRED: 757
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 5/764 fikstür fiyatlandı; 196 etkinlik döndü; 5 tam kimlik eşleşmesi; 154 MBS=1 olmadığı için atlandı; 42 MBS=1 etkinlikten 5 tam kimlik eşleşmesi; 5 gerçek takım adı uyuşmazlığı; 11 etkinlikte aynı saatte SportScore fikstürü yok; 20 etkinlikte aynı saat/lig fikstürü yok; 1 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 15 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: [{'event_id': '3452287', 'iddaa_home': 'Sivasspor', 'iddaa_away': 'Samsunspor', 'iddaa_competition': 'Türkiye Kupası', 'sportscore_fixtures': [{'home': 'Sivasspor', 'away': 'Samsunspor', 'competition': 'Turkish Cup'}], 'kickoff_utc': '2026-12-23T12:00:00+00:00'}]; örnek takım uyuşmazlıkları: [{'event_id': '3402775', 'iddaa_home': 'Miami', 'iddaa_away': 'Chicago', 'iddaa_competition': 'ABD Amerika Basketbol Ligi', 'kickoff_utc': '2026-12-24T00:30:00+00:00', 'same_time_fixture_candidate_count': 3, 'same_time_fixture_candidates': [{'home': 'Boston Celtics', 'away': 'Portland Trail Blazers', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Brooklyn Nets', 'away': 'San Antonio Spurs', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'New York Knicks', 'away': 'Utah Jazz', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Boston Celtics', 'away': 'Portland Trail Blazers', 'competition': 'National Basketball Association'}, {'home': 'Brooklyn Nets', 'away': 'San Antonio Spurs', 'competition': 'National Basketball Association'}, {'home': 'New York Knicks', 'away': 'Utah Jazz', 'competition': 'National Basketball Association'}]}, {'event_id': '3402777', 'iddaa_home': 'Boston', 'iddaa_away': 'Portland', 'iddaa_competition': 'ABD Amerika Basketbol Ligi', 'kickoff_utc': '2026-12-24T00:30:00+00:00', 'same_time_fixture_candidate_count': 3, 'same_time_fixture_candidates': [{'home': 'Boston Celtics', 'away': 'Portland Trail Blazers', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Brooklyn Nets', 'away': 'San Antonio Spurs', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'New York Knicks', 'away': 'Utah Jazz', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Boston Celtics', 'away': 'Portland Trail Blazers', 'competition': 'National Basketball Association'}, {'home': 'Brooklyn Nets', 'away': 'San Antonio Spurs', 'competition': 'National Basketball Association'}, {'home': 'New York Knicks', 'away': 'Utah Jazz', 'competition': 'National Basketball Association'}]}, {'event_id': '3402769', 'iddaa_home': 'Brooklyn', 'iddaa_away': 'San Antonio', 'iddaa_competition': 'ABD Amerika Basketbol Ligi', 'kickoff_utc': '2026-12-24T00:30:00+00:00', 'same_time_fixture_candidate_count': 3, 'same_time_fixture_candidates': [{'home': 'Boston Celtics', 'away': 'Portland Trail Blazers', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Brooklyn Nets', 'away': 'San Antonio Spurs', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'New York Knicks', 'away': 'Utah Jazz', 'competition': 'National Basketball Association', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Boston Celtics', 'away': 'Portland Trail Blazers', 'competition': 'National Basketball Association'}, {'home': 'Brooklyn Nets', 'away': 'San Antonio Spurs', 'competition': 'National Basketball Association'}, {'home': 'New York Knicks', 'away': 'Utah Jazz', 'competition': 'National Basketball Association'}]}]; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League', 'Australia W-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-16 → 2026-12-23
- Sonuç akışından kabul edilen tamamlanmış kayıt: 0
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 20
- Toplam kabul edilen tamamlanmış kayıt: 20
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 20
- Başlama zamanı geçmiş bekleyen tahmin: 179
- Sağlayıcıdan alınan ham kayıt: 800
- Tamamlanmış sonuç olarak kabul edilen: 20
- Tahminle eşleşen maç: 20
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 159
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 159

### Football
- Başlamış bekleyen tahmin: 43
- Ham sonuç kaydı: 400
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 400
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 5
- Toplam kabul edilen tamamlanmış sonuç: 5
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 5
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 5
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 38
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 38
- Bu sporda yeni sonuçlandırılan tahmin: 5
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 3
- Detay aramasıyla doğrulanan: 5
- Tamamlanmamış/geçersiz detay yanıtı: 20
- Maç kimliği uyuşmazlığı: 8
- Detay isteği hatası: 7
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "provider_away": "Vitoria SC (W)", "provider_competition": "Portugal Campeonato Nacional Feminino", "provider_home": "Braga Women", "provider_id": "8yomo4hykg4xq0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "4wyrn4hyeo56q86", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "9a397b9a95f7259dbd466c219c5536c691bf37bc9ec0e5edc612c58ba9af96e3", "provider_away": "LD Alajuelense", "provider_competition": "Costa Rica Primera Division", "provider_home": "CS Cartagines", "provider_id": "4wyrn4hyeo56q86", "provider_time": "2026-12-27T02:00:00+00:00", "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 136
- Ham sonuç kaydı: 400
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 400
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 15
- Toplam kabul edilen tamamlanmış sonuç: 15
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 15
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 15
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 121
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 121
- Bu sporda yeni sonuçlandırılan tahmin: 15
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 96
- Detay aramasıyla doğrulanan: 15
- Tamamlanmamış/geçersiz detay yanıtı: 25
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "provider_away": "Killester Dublin", "provider_competition": "Basketball Ireland", "provider_home": "Eanna", "provider_id": "pxwrx5tx4z19qyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "y39mp4t0l3gemoj", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ba21c9b167dafdd399d1847a2b20f418694f3c68ab1788768ab09494016b88b1", "provider_away": "Generali Okapi Aalstar", "provider_competition": "BNXT", "provider_home": "Kortrijk", "provider_id": "y39mp4t0l3gemoj", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-20T14:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"lookup_candidate": "k82re8t0kygprep", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "bc75f34966fc05352a0ee7b9a553d9e6de6aad4f1f400e8ffc22b3f4665c1fd3", "result_event": {"away": "CAB Estepona Women", "away_slug": "cab-estepona-women", "competition": "Liga Femenina de Baloncesto", "competition_slug": "liga-femenina-de-baloncesto", "home": "Leganes Women", "home_slug": "leganes-women", "kickoff": "2026-12-22T18:00:00+00:00", "provider_match_id": "k82re8t0kygprep"}}
- Detay araması örneği: {"lookup_candidate": "cbbd_376123", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "9ebfdc17672400845339bf9b6044c1dd41164cc66d1020abd1179a36cf57228e", "result_event": {"away": "Sacred Heart Pioneers", "away_slug": "sacred-heart-pioneers", "competition": "NCAA Division I Men's Basketball", "competition_slug": "ncaa-division-i-mens-basketball", "home": "Kentucky Wildcats", "home_slug": "kentucky-wildcats", "kickoff": "2026-12-22T18:00:00+00:00", "provider_match_id": "cbbd_376123"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_373257", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "4d3a97341e9e8933f4e63fa4ae3c9de36a72ec3ab27bf136213eddb921384c46", "provider_away": "Wright State Raiders", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "Miami (OH) RedHawks", "provider_id": "cbbd_373257", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-23T00:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 744
- Pazar gözlemi: 11058
- Brier: 0.16917656139508427
- Log-loss: 0.4927374480443588
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7372942665943208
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
- Durum: SUCCEEDED

### Kritik İnceleme ve Bulgular

Yukarıda sunulan **QUANTITATIVE RISK ENGINE V8.0** raporu, veri bilimi ve risk yönetimi disipliniyle hazırlanmış kapsamlı bir kantitatif sports analizi çıktısıdır. Raporun, paylaşılan veriler çerçevesindeki teknik ve istatistiksel değerlendirmesi aşağıda yer almaktadır:

1. **Veri Kalitesi ve Eşik Uyumu:**
   * Raporun baz aldığı minimum veri kalitesi eşiği **80/100** olarak belirlenmiştir ve analiz edilen ana maçların (örneğin *Machida Zelvia - Kashiwa Reysol*, *Sanfrecce Hiroshima - Gamba Osaka*, *Zalgiris Kaunas - Valencia* vb.) veri kalitesi skorları **95/100** seviyesindedir. Bu durum, incelenen ana fikstürlerin belirlenen minimum eşiğin oldukça üzerinde veri kalitesine sahip olduğunu gösterir.

2. **Oran Entegrasyonu ve Fiyat Paritesi:**
   * `iddaa.com` fiyat paritesi **DOĞRULANDI** olarak raporlanmıştır. Ancak doğrudan eşleştirme teşhisinde, taranan 764 gelecek fikstürden yalnızca 5'inin (`11.9%` oran durumu içinde) doğrudan MBS=1 ve kesin iddaa.com akışıyla tam olarak fiyatlandığı görülmektedir. 
   * Çoğu maçta güncel iddaa oranı bulunamadığı için sistem, bahis filtrelerinde `ODDS_REQUIRED` veya `NO_POSITIVE_EXPECTED_VALUE` (örneğin *Machida Zelvia - Kashiwa Reysol* maçındaki *under_3_5* pazarında EV=-0.1245) nedeniyle pozitif beklenti değeri üretmemiştir.

3. **Bahis Öneri Durumu:**
   * Sistem, önceden belirlenen katı güvenlik kapıları (MBS=1, tam iddaa.com fiyat paritesi, güncellik, veri kalitesi >= 80, model/MC/stress/bootstrap olasılığı >= 70% ve bootstrap alt sınırı >= 70%) gereği, **bu çalıştırmada pozitif beklenen değere (EV) sahip ve tüm kapıları geçen hiçbir bahis önermemiştir**. 
   * Rapor net bir şekilde vurgulamaktadır: **"Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor."**

4. **Model Sınırlamaları ve Uyarılar:**
   * Model çıktıları; gol oranlarının takımın attığı ve rakibin yediği gol ortalamalarının eşit ağırlıklı birleşimi olduğunu, xG, kadro/sakatlık, lig bazlı düzeltmeler ve uzatma/tempo faktörlerinin bu temel sürümde yer almadığını açıkça belirtmektedir. Poisson varsayımı ve 12 gol dağılım sınırı model belirsizliği taşımaktadır.

---
*Yasal Uyarı / Bilgilendirme:* Yukarıdaki değerlendirme yalnızca sunulan deterministik Python raporunun eleştirel bir incelemesidir. Yapay zeka yorumları istatistiksel doğrulama niteliği taşımaz; hiçbir şekilde bahis kârı veya kazanma garantisi vaat etmez.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
