# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T19:45:41.924809+00:00
- Futbol fikstürü: 675
- Basketbol fikstürü: 181
- Analize uygun maç: 8
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T19:45:04.457623+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 11
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 0
- Zaten kayıtlı olduğu için atlanan: 835
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=4000000, Stres testi=2000000, Bootstrap=400000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 3

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 835
- BELOW_MINIMUM_CONFIDENCE: 3
- NO_POSITIVE_EXPECTED_VALUE: 4
- ODDS_REQUIRED: 827
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 1
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 8/846 fikstür fiyatlandı; 241 etkinlik döndü; 8 tam kimlik eşleşmesi; 216 MBS=1 olmadığı için atlandı; 25 MBS=1 etkinlikten 8 tam kimlik eşleşmesi; 0 gerçek takım adı uyuşmazlığı; 6 etkinlikte aynı saatte SportScore fikstürü yok; 11 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 12 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League', 'Australia W-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 0
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 3
- Toplam kabul edilen tamamlanmış kayıt: 3
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 3
- Başlama zamanı geçmiş bekleyen tahmin: 146
- Sağlayıcıdan alınan ham kayıt: 800
- Tamamlanmış sonuç olarak kabul edilen: 3
- Tahminle eşleşen maç: 3
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 143
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 143

### Football
- Başlamış bekleyen tahmin: 54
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
- Sonucu bulunmayan geçmiş tahmin: 53
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 53
- Bu sporda yeni sonuçlandırılan tahmin: 1
- Detay araması denemesi: 20
- Çalıştırma başına detay sorgu bütçesi: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 34
- Detay aramasıyla doğrulanan: 1
- Tamamlanmamış/geçersiz detay yanıtı: 12
- Maç kimliği uyuşmazlığı: 4
- Detay isteği hatası: 3
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "4wyrn4hyeo56q86", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "9a397b9a95f7259dbd466c219c5536c691bf37bc9ec0e5edc612c58ba9af96e3", "provider_away": "LD Alajuelense", "provider_competition": "Costa Rica Primera Division", "provider_home": "CS Cartagines", "provider_id": "4wyrn4hyeo56q86", "provider_time": "2026-12-27T02:00:00+00:00", "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"lookup_candidate": "2y8m4zhvjg2xql0", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "b7c849422de9bacd5098cd10fa55e2f6386fb1f92c72e9480b934c4b33acc68d", "result_event": {"away": "Al Rabita Al Silaim", "away_slug": "al-rabita-al-silaim", "competition": "Sudanese Premier League", "competition_slug": "sudanese-premier-league", "home": "Al-Hilal Omdurman B", "home_slug": "al-hilal-omdurman-b", "kickoff": "2026-12-22T13:00:00+00:00", "provider_match_id": "2y8m4zhvjg2xql0"}}
- Detay araması örneği: {"lookup_candidate": "6ypq3nhk69zomd7", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "5bd1e71a363f13ad82d680f3d43a0957c06e3f12f2c80985f176c9cdce9d0c8a", "result_event": {"away": "Saint Eloi Lupopo", "away_slug": "saint-eloi-lupopo", "competition": "DR Congo Vodacom Ligue 1", "competition_slug": "dr-congo-vodacom-ligue-1", "home": "Malole", "home_slug": "malole", "kickoff": "2026-12-22T11:00:00+00:00", "provider_match_id": "6ypq3nhk69zomd7"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "x7lm7phxo33ym2w", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "50966d2645cbc0fb55add6c6b5ba670876c0e04b6a33b816faa1182f4d25aaad", "provider_away": "Hutteen FC", "provider_competition": "Syrian Premier League", "provider_home": "Damascus Al-Ahli", "provider_id": "x7lm7phxo33ym2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T13:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 92
- Ham sonuç kaydı: 400
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 400
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 2
- Toplam kabul edilen tamamlanmış sonuç: 2
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 2
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 2
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 90
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 90
- Bu sporda yeni sonuçlandırılan tahmin: 2
- Detay araması denemesi: 20
- Çalıştırma başına detay sorgu bütçesi: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 72
- Detay aramasıyla doğrulanan: 2
- Tamamlanmamış/geçersiz detay yanıtı: 18
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "provider_away": "Killester Dublin", "provider_competition": "Basketball Ireland", "provider_home": "Eanna", "provider_id": "pxwrx5tx4z19qyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"lookup_candidate": "l7oqd4t85eykq51", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "dc8b889f79d9c747f14384c1425b363d55e6561c9104c83e2ab240ee6441ef07", "result_event": {"away": "Sloga", "away_slug": "sloga", "competition": "Serbia Basketball League", "competition_slug": "serbia-basketball-league", "home": "KK Radnicki", "home_slug": "kk-radnicki", "kickoff": "2026-12-22T15:30:00+00:00", "provider_match_id": "l7oqd4t85eykq51"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_373256", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "5ca8c02284e67f85a56d4f99195230bc5a5392182c4a925cf53613d2aeaa88fe", "provider_away": "Charleston Southern Buccaneers", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "IU Indianapolis Jaguars", "provider_id": "cbbd_373256", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T17:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_376146", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "3f0f86561e30df809c0a78739fda1a01bf6dc71c1ed23b2ff4f79f2498b8962e", "provider_away": "Alabama A&M Bulldogs", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "NC State Wolfpack", "provider_id": "cbbd_376146", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomovtgpen7q0j", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "box_score", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "5cef5c649b3bcaec155a59d2835c2a7589422f516c23a7fd834d33fadd142b86", "provider_away": "Olympiacos Piraeus B.C.", "provider_competition": "EuroLeague", "provider_home": "Bayern Munchen", "provider_id": "8yomovtgpen7q0j", "provider_scores": {"away": "47", "home": "31"}, "provider_time": "2026-12-22T19:00:00+00:00", "score_keys": [], "status": "live", "status_text": "Half time"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 683
- Pazar gözlemi: 10128
- Brier: 0.16769659531161396
- Log-loss: 0.48850642943645733
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7397314375987362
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

### Kritik İnceleme ve Doğruluk Raporu

Rapor metninde yer alan deterministik veri ve kısıtlamalar çerçevesinde, sunulan nicel risk motoru çıktısının kritik incelemesi aşağıdadır:

1. **Veri Kalitesi ve Eşik Uyumu:**
   - Rapor genelinde uygulanan **minimum veri kalitesi eşiği 80/100** olarak sabit tutulmuştur. Bu eşiğin altında kalan (örneğin *Bengaluru U21 - FC Madras U21* (76), *Meiji IM University Women - Shūnan University Women* (69), *SSD Ottavia - Campus Eur 1960* (56) gibi) maçlar veri kalitesi yetersiz gerekçesiyle analiz dışı bırakılmıştır. Bu durum, motorun veri kalitesi kurallarına tam uyduğunu göstermektedir.

2. **Bahis Filtreleri ve Güvenlik Kapıları:**
   - Sistem, tüm güvenlik kapılarından (MBS=1, fiyat paritesi, güncellik, minimum olasılık ve veri kalitesi eşikleri) geçen **hiçbir pozitif EV (beklenen değer) adayı bulamamıştır**. 
   - İlgili filtrelerde yer alan maçlar; *BELOW_MINIMUM_CONFIDENCE*, *NO_POSITIVE_EXPECTED_VALUE*, *ODDS_REQUIRED* ve *SIMULATION_CONFIDENCE_BELOW_MINIMUM* kategorilerinde filtrelenmiştir.
   - Sonuç olarak, raporda **oynanabilir (nitelikli) hiçbir bahis önerisi yer almamaktadır** (Örn: *Inter Milan - Lazio* maçı `VALUE_CANDIDATE_REVIEW` statüsünde incelenmiş ancak sistem genelinde pozitif EV barajını geçen veya tüm kapıları aşan bir kupon/öneri üretilmemiştir).

3. **Oran ve Fiyat Paritesi:**
   - Doğrudan iddaa.com akışı kullanılmış olup, iddaa.com fiyat paritesi **DOĞRULANDI** olarak rapora işlenmiştir. 846 gelecek fikstürden 8 tanesinin kesin fikstürle eşleştiği ve fiyatlandığı (32.0% MBS=1 eşleşme oranı dahilinde) belirtilmiştir.

4. **Model Sınırlamaları ve Uyarılar:**
   - Motor, temel sürüm kısıtlamaları gereği xG, kadro, sakatlık, rakip gücü düzeltmeleri ve detaylı tempo/uzatma faktörlerinin bu aşamada yer almadığını açıkça model uyarılarıyla belirtmektedir. 
   - Olasılık hesaplamaları ve Monte Carlo/Stres/Bootstrap simülasyon sonuçları (örneğin *Inter Milan - Lazio* için MC=75.9%, stres=66.0%) istatistiksel birer model çıktısıdır; kesinlik veya kazanç garantisi **kesinlikle içermez**.

**Özet Değerlendirme:** Rapor, veri kalitesi ve güvenlik filtrelerini katı bir şekilde uygulamış, eşikleri karşılamayan veya pozitif beklenen değer üretmeyen hiçbir maç için yönlendirme yapmamıştır. Mevcut haliyle sistem, korumacı risk yönetimi protokollerine uygun çalışmaktadır.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
