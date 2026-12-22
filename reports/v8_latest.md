# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T11:32:41.725900+00:00
- Futbol fikstürü: 748
- Basketbol fikstürü: 252
- Analize uygun maç: 47
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T11:39:37.659455+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 10
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 36
- Zaten kayıtlı olduğu için atlanan: 952
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=23500000, Stres testi=11750000, Bootstrap=2350000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 20

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 988
- BELOW_MINIMUM_CONFIDENCE: 9
- NO_POSITIVE_EXPECTED_VALUE: 1
- ODDS_REQUIRED: 977
- VALUE_CANDIDATE_REVIEW: 1
- Pozitif EV ve en az %70 model olasılığı koşulunu geçen adaylar (manuel kontrol gerekir):
- football | Inter Milan - Lazio | btts_yes | P=74.5% | oran=1.36 | EV/birim=0.0136 | kalite=95 | 2026-12-22T20:00:00+00:00

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 11/996 fikstür fiyatlandı; 318 etkinlik döndü; 11 tam kimlik eşleşmesi; 275 MBS=1 olmadığı için atlandı; 3 gerçek takım adı uyuşmazlığı; 9 etkinlikte aynı saatte SportScore fikstürü yok; 20 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 15 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: [{'event_id': '3466193', 'iddaa_home': 'Shimizu', 'iddaa_away': 'Kashima', 'iddaa_competition': 'Japonya İmparatorluk Kupası', 'kickoff_utc': '2026-12-23T10:00:00+00:00', 'same_time_fixture_candidate_count': 13, 'same_time_fixture_candidates': [{'home': 'Galatasaray SK Women', 'away': 'Giresun Sanayispor Women', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': '1207 Antalya Muratpasa Women', 'away': 'Yuksekova Belediyespor (W)', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Trabzonspor Women', 'away': 'Kayseri Kadin Women', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Amedspor Women', 'away': 'Besiktas Women', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Ankara BB Fomget GS', 'away': 'Bakirkoy Kadin (W)', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Hakkarigucu SK Women', 'away': 'Haymanaspor (W)', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Cekmekoy BilgiDoga(W)', 'away': 'Unye Gucu FK Women', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Mingachevir', 'away': 'FK MOIK Baku', 'competition': 'Azerbaijan First Division', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Bandirmaspor', 'away': 'Genclerbirligi S.K.', 'competition': 'Turkish Cup', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Shimizu S-Pulse', 'away': 'Kashima Antlers', 'competition': "Japanese Emperor's Cup", 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Shimizu S-Pulse', 'away': 'Kashima Antlers', 'competition': "Japanese Emperor's Cup"}, {'home': 'Yokohama FC', 'away': 'Yokohama F. Marinos', 'competition': "Japanese Emperor's Cup"}]}, {'event_id': '3466183', 'iddaa_home': 'FC Machida Zelvia', 'iddaa_away': 'Kashiwa', 'iddaa_competition': 'Japonya İmparatorluk Kupası', 'kickoff_utc': '2026-12-23T09:30:00+00:00', 'same_time_fixture_candidate_count': 3, 'same_time_fixture_candidates': [{'home': 'Machida Zelvia', 'away': 'Kashiwa Reysol', 'competition': "Japanese Emperor's Cup", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Sanfrecce Hiroshima', 'away': 'Gamba Osaka', 'competition': "Japanese Emperor's Cup", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Indian Air Force', 'away': 'Garhwal Diamond', 'competition': 'IND DSD', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Machida Zelvia', 'away': 'Kashiwa Reysol', 'competition': "Japanese Emperor's Cup"}, {'home': 'Sanfrecce Hiroshima', 'away': 'Gamba Osaka', 'competition': "Japanese Emperor's Cup"}]}, {'event_id': '3466178', 'iddaa_home': 'Yokohama', 'iddaa_away': 'Yokohama Marinos', 'iddaa_competition': 'Japonya İmparatorluk Kupası', 'kickoff_utc': '2026-12-23T10:00:00+00:00', 'same_time_fixture_candidate_count': 13, 'same_time_fixture_candidates': [{'home': 'Galatasaray SK Women', 'away': 'Giresun Sanayispor Women', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': '1207 Antalya Muratpasa Women', 'away': 'Yuksekova Belediyespor (W)', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Trabzonspor Women', 'away': 'Kayseri Kadin Women', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Amedspor Women', 'away': 'Besiktas Women', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Ankara BB Fomget GS', 'away': 'Bakirkoy Kadin (W)', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Hakkarigucu SK Women', 'away': 'Haymanaspor (W)', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Cekmekoy BilgiDoga(W)', 'away': 'Unye Gucu FK Women', 'competition': "Turkish Women's Super League", 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Mingachevir', 'away': 'FK MOIK Baku', 'competition': 'Azerbaijan First Division', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Bandirmaspor', 'away': 'Genclerbirligi S.K.', 'competition': 'Turkish Cup', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Shimizu S-Pulse', 'away': 'Kashima Antlers', 'competition': "Japanese Emperor's Cup", 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Shimizu S-Pulse', 'away': 'Kashima Antlers', 'competition': "Japanese Emperor's Cup"}, {'home': 'Yokohama FC', 'away': 'Yokohama F. Marinos', 'competition': "Japanese Emperor's Cup"}]}]; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball D2', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 7
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 13
- Toplam kabul edilen tamamlanmış kayıt: 20
- Yinelenen aynı-olay sonuç kayıtları: 1
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 20
- Başlama zamanı geçmiş bekleyen tahmin: 73
- Sağlayıcıdan alınan ham kayıt: 730
- Tamamlanmış sonuç olarak kabul edilen: 20
- Tahminle eşleşen maç: 20
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 53
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 53

### Football
- Başlamış bekleyen tahmin: 37
- Ham sonuç kaydı: 332
- Bekleyen tahminlerle kesin eşleşen ham aday: 7
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 325
- Sonuç akışında kabul edilen tamamlanmış sonuç: 7
- Detay sorgusuyla eklenen tamamlanmış sonuç: 2
- Toplam kabul edilen tamamlanmış sonuç: 9
- Aynı olaya ait yinelenen sonuç kaydı: 1
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 9
- Kesin maç alanlarıyla eşleşen: 1
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 9
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 28
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 28
- Bu sporda yeni sonuçlandırılan tahmin: 9
- Detay araması denemesi: 38
- Detay aramasıyla doğrulanan: 2
- Tamamlanmamış/geçersiz detay yanıtı: 26
- Maç kimliği uyuşmazlığı: 2
- Detay isteği hatası: 8
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "provider_away": "Vitoria SC (W)", "provider_competition": "Portugal Campeonato Nacional Feminino", "provider_home": "Braga Women", "provider_id": "8yomo4hykg4xq0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 36
- Ham sonuç kaydı: 398
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 398
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 11
- Toplam kabul edilen tamamlanmış sonuç: 11
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 11
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 11
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 25
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 25
- Bu sporda yeni sonuçlandırılan tahmin: 11
- Detay araması denemesi: 54
- Detay aramasıyla doğrulanan: 11
- Tamamlanmamış/geçersiz detay yanıtı: 40
- Maç kimliği uyuşmazlığı: 3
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
- Toplam sonuçlandırılmış tahmin: 613
- Pazar gözlemi: 9118
- Brier: 0.16373330664841404
- Log-loss: 0.47715102910394586
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.745229216933538
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: FAILED
- Hata kodu: HTTP_503

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
