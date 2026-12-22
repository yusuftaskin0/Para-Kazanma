# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T19:21:25.977453+00:00
- Futbol fikstürü: 663
- Basketbol fikstürü: 187
- Analize uygun maç: 17
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T19:20:44.491338+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 4
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 8
- Zaten kayıtlı olduğu için atlanan: 836
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=8500000, Stres testi=4250000, Bootstrap=850000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 2

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 844
- BELOW_MINIMUM_CONFIDENCE: 4
- NO_POSITIVE_EXPECTED_VALUE: 4
- ODDS_REQUIRED: 835
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 1
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 9/848 fikstür fiyatlandı; 248 etkinlik döndü; 9 tam kimlik eşleşmesi; 221 MBS=1 olmadığı için atlandı; 27 MBS=1 etkinlikten 9 tam kimlik eşleşmesi; 0 gerçek takım adı uyuşmazlığı; 6 etkinlikte aynı saatte SportScore fikstürü yok; 12 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 12 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League', 'Australia W-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 1
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 1
- Toplam kabul edilen tamamlanmış kayıt: 2
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 2
- Başlama zamanı geçmiş bekleyen tahmin: 135
- Sağlayıcıdan alınan ham kayıt: 800
- Tamamlanmış sonuç olarak kabul edilen: 2
- Tahminle eşleşen maç: 2
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 133
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 133

### Football
- Başlamış bekleyen tahmin: 46
- Ham sonuç kaydı: 400
- Bekleyen tahminlerle kesin eşleşen ham aday: 1
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 399
- Sonuç akışında kabul edilen tamamlanmış sonuç: 1
- Detay sorgusuyla eklenen tamamlanmış sonuç: 0
- Toplam kabul edilen tamamlanmış sonuç: 1
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 1
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 1
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 45
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 45
- Bu sporda yeni sonuçlandırılan tahmin: 1
- Detay araması denemesi: 20
- Çalıştırma başına detay sorgu bütçesi: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 26
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 14
- Maç kimliği uyuşmazlığı: 4
- Detay isteği hatası: 2
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "provider_away": "Vitoria SC (W)", "provider_competition": "Portugal Campeonato Nacional Feminino", "provider_home": "Braga Women", "provider_id": "8yomo4hykg4xq0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"lookup_candidate": "2y8m4zhvjg2xql0", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "b7c849422de9bacd5098cd10fa55e2f6386fb1f92c72e9480b934c4b33acc68d", "result_event": {"away": "Al Rabita Al Silaim", "away_slug": "al-rabita-al-silaim", "competition": "Sudanese Premier League", "competition_slug": "sudanese-premier-league", "home": "Al-Hilal Omdurman B", "home_slug": "al-hilal-omdurman-b", "kickoff": "2026-12-22T13:00:00+00:00", "provider_match_id": "2y8m4zhvjg2xql0"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l7oqdehgv676r51", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "fb923523778ea5412d85c5f1ff67f89d5ef60a14740429cae46ec642474f5155", "provider_away": "Bournemouth AFC U21", "provider_competition": "English U21 Premier League", "provider_home": "Newcastle U21", "provider_id": "l7oqdehgv676r51", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-21T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 89
- Ham sonuç kaydı: 400
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 400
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
- Sonucu bulunmayan geçmiş tahmin: 88
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 88
- Bu sporda yeni sonuçlandırılan tahmin: 1
- Detay araması denemesi: 20
- Çalıştırma başına detay sorgu bütçesi: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 69
- Detay aramasıyla doğrulanan: 1
- Tamamlanmamış/geçersiz detay yanıtı: 17
- Maç kimliği uyuşmazlığı: 2
- Detay isteği hatası: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4jwq25tz24jnq0v", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "606b788d0e6870dcbd5d4d0f91e929ee14950705899cf49bd03bdc0b49504cc4", "provider_away": "Zwolle", "provider_competition": "BNXT", "provider_home": "Feyenoord Basketbal Rotterdam", "provider_id": "4jwq25tz24jnq0v", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "x7lm73t36ogzr2w", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "33fe0e676bfd48d26435620ef89b18aa61c439fee7726a3be6db18fde14f5864", "provider_away": "Spirou Charleroi", "provider_competition": "BNXT", "provider_home": "Kangoeroes Mechelen", "provider_id": "x7lm73t36ogzr2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_376147", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "46d1b6897c85feade61dfb1d8461abb86874b48443389727c42ff130e10f7577", "provider_away": "Coastal Carolina Chanticleers", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "William & Mary Tribe", "provider_id": "cbbd_376147", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T17:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r02t6zok6qz8", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e53ecb120f7cc72d2d2b6c62e8ef925853e753d8c0e6675ef608103c26a851f0", "provider_away": "LTi Giessen 46ers", "provider_competition": "2.Basketball Bundesliga ProA", "provider_home": "Weissenhorn Youngstars", "provider_id": "jw2r02t6zok6qz8", "provider_scores": {"away": "18", "home": "18"}, "provider_time": "2026-12-22T18:00:00+00:00", "score_keys": [], "status": "live", "status_text": "1st quarter"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_376123", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "9ebfdc17672400845339bf9b6044c1dd41164cc66d1020abd1179a36cf57228e", "provider_away": "Sacred Heart Pioneers", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "Kentucky Wildcats", "provider_id": "cbbd_376123", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 679
- Pazar gözlemi: 10066
- Brier: 0.16756701389322762
- Log-loss: 0.48817697276339
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7399165507649513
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

### Kantitatif Risk Raporu Kritik İncelemesi

Aşağıdaki değerlendirme, **QUANTITATIVE RISK ENGINE V8.0** raporunun sunduğu veriler, filtreler ve kısıtlamalar çerçevesinde, hiçbir harici varsayım, oran veya veri eklenmeden hazırlanmıştır:

1. **Veri Kalitesi ve Eşik Uyumu:**
   - Rapor için belirlenen otoriter minimum veri kalitesi eşiği **80/100**'dür. Rapor genelinde incelenen ana maçların veri kalitesi bu eşiği (çoğunlukla 95/100 seviyesinde) sağlamaktadır. Ancak filtrelenen bazı maçlarda (örneğin *Bengaluru U21 - FC Madras U21*: 76/100, *Altay Spor KulubuU19 - Soke 1970 SK U19*: 75/100) veri kalitesi yetersiz bulunarak değerlendirme dışı bırakılmıştır.

2. **Oran Durumu ve Eşleştirme Teşhisi:**
   - Doğrudan iddaa.com akışından gelen verilere göre, değerlendirilen 848 gelecek fikstürden yalnızca 9 tanesinin MBS=1 etkinliğinin fiyatı kesin fikstürle eşleştiği (%33.3 MBS=1 etkinliklerinde tam kimlik eşleşme oranı) rapor edilmiştir. 
   - Sistemde 835 adet maç için `ODDS_REQUIRED` (güncel iddaa oranı yok/gerekiyor) filtresi uygulanmıştır. Bu durum, geniş çaplı bir fikstür taranmasına rağmen iddaa.com entegrasyonunda oran kapsamının sınırlı kaldığını göstermektedir.

3. **Bahis Adayı ve Beklenen Değer (EV) Filtreleri:**
   - Raporda yer alan *Inter Milan - Lazio* maçı için `over_2_5` pazarı `VALUE_CANDIDATE_REVIEW` olarak işaretlenmiş, ancak model güven ve simülasyon sınırları gereği (veya diğer güvenlik kapıları nedeniyle) bu çalıştırmada **tüm güvenlik kapılarını geçen pozitif-EV adayı bulunmadığı** açıkça belirtilmiştir.
   - Diğer analiz edilen maçlarda (*Sporting CP - Estoril*, *Machida Zelvia - Kashiwa Reysol*, *Sanfrecce Hiroshima - Gamba Osaka*, *Shimizu S-Pulse - Kashima Antlers*, *Yokohama FC - Yokohama F. Marinos*, *Virtus Bologna - Real Madrid*, *Zalgiris Kaunas - Valencia*, *Washington Wizards - Toronto Raptors*) oranlar ve olasılıklar incelenmiş; ancak `BELOW_MINIMUM_CONFIDENCE`, `NO_POSITIVE_EXPECTED_VALUE` veya `ODDS_REQUIRED` filtreleri nedeniyle hiçbir maç **oynanabilir bahis önerisi** statüsüne ulaşamamıştır.

4. **Model Kısıtlamaları ve İstatistiksel Güvenilirlik:**
   - Model uyarılarında açıkça belirtildiği üzere; gol oranları takımın attığı ve rakibin yediği gol ortalamalarının eşit ağırlıklı birleşimi olup, lig ortalaması, xG, kadro/sakatlık ve rakip gücü düzeltmeleri bu temel sürümde yer almamaktadır. Poisson varsayımı ve 12 gol dağılım sınırı model belirsizliği taşımaktadır.
   - Performans değerlendirmesinde Brier skoru **0.1675**, log-loss ise **0.4881** olarak raporlanmıştır.

**Sonuç:** Rapor, katı veri kalitesi (80/100) ve olasılık/EV güvenlik kapılarını uygulayarak **bu çalıştırmada bahis önermemiştir**. Tüm veriler istatistiksel ve deterministiktir; kazanç garantisi kesinlikle söz konusu değildir.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
