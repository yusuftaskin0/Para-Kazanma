# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T21:21:09.937255+00:00
- Futbol fikstürü: 663
- Basketbol fikstürü: 165
- Analize uygun maç: 6
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T21:20:36.618560+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 11
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 0
- Zaten kayıtlı olduğu için atlanan: 817
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=3000000, Stres testi=1500000, Bootstrap=300000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 11

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 817
- BELOW_MINIMUM_CONFIDENCE: 2
- NO_POSITIVE_EXPECTED_VALUE: 4
- ODDS_REQUIRED: 811
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 6/828 fikstür fiyatlandı; 224 etkinlik döndü; 6 tam kimlik eşleşmesi; 202 MBS=1 olmadığı için atlandı; 22 MBS=1 etkinlikten 6 tam kimlik eşleşmesi; 0 gerçek takım adı uyuşmazlığı; 6 etkinlikte aynı saatte SportScore fikstürü yok; 10 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 9 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League', 'Australia W-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 0
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 11
- Toplam kabul edilen tamamlanmış kayıt: 11
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 11
- Başlama zamanı geçmiş bekleyen tahmin: 155
- Sağlayıcıdan alınan ham kayıt: 800
- Tamamlanmış sonuç olarak kabul edilen: 11
- Tahminle eşleşen maç: 11
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 144
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 144

### Football
- Başlamış bekleyen tahmin: 52
- Ham sonuç kaydı: 400
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 400
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 6
- Toplam kabul edilen tamamlanmış sonuç: 6
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 6
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 6
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 46
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 46
- Bu sporda yeni sonuçlandırılan tahmin: 6
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 12
- Detay aramasıyla doğrulanan: 6
- Tamamlanmamış/geçersiz detay yanıtı: 24
- Maç kimliği uyuşmazlığı: 5
- Detay isteği hatası: 5
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "provider_away": "Vitoria SC (W)", "provider_competition": "Portugal Campeonato Nacional Feminino", "provider_home": "Braga Women", "provider_id": "8yomo4hykg4xq0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "4wyrn4hyeo56q86", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "9a397b9a95f7259dbd466c219c5536c691bf37bc9ec0e5edc612c58ba9af96e3", "provider_away": "LD Alajuelense", "provider_competition": "Costa Rica Primera Division", "provider_home": "CS Cartagines", "provider_id": "4wyrn4hyeo56q86", "provider_time": "2026-12-27T02:00:00+00:00", "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 103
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
- Sonucu bulunmayan geçmiş tahmin: 98
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 98
- Bu sporda yeni sonuçlandırılan tahmin: 5
- Detay araması denemesi: 40
- Çalıştırma başına detay sorgu bütçesi: 40
- Sonraki uzlaştırma turuna bırakılan tahmin: 63
- Detay aramasıyla doğrulanan: 5
- Tamamlanmamış/geçersiz detay yanıtı: 32
- Maç kimliği uyuşmazlığı: 3
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4jwq25tz24jnq0v", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "606b788d0e6870dcbd5d4d0f91e929ee14950705899cf49bd03bdc0b49504cc4", "provider_away": "Zwolle", "provider_competition": "BNXT", "provider_home": "Feyenoord Basketbal Rotterdam", "provider_id": "4jwq25tz24jnq0v", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4gwjqyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "20f3005aa1ad6edeec08c92b31908a556549f3487104a513f5f90d9147f4088e", "provider_away": "Belgacom Liege Basket", "provider_competition": "BNXT", "provider_home": "Stella Artois Leuven Bears", "provider_id": "pxwrx5tx4gwjqyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "vjxm8xt5185kq6o", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "124c1183d287330040c9453761a55e277c4bd81cb07d1ce69c3b8b8cf5d08b49", "provider_away": "Bord Gais Neptune Co", "provider_competition": "Basketball Ireland", "provider_home": "Sligo", "provider_id": "vjxm8xt5185kq6o", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "To be determined"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_376147", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "46d1b6897c85feade61dfb1d8461abb86874b48443389727c42ff130e10f7577", "provider_away": "Coastal Carolina Chanticleers", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "William & Mary Tribe", "provider_id": "cbbd_376147", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T17:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_373256", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "5ca8c02284e67f85a56d4f99195230bc5a5392182c4a925cf53613d2aeaa88fe", "provider_away": "Charleston Southern Buccaneers", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "IU Indianapolis Jaguars", "provider_id": "cbbd_373256", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T17:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 699
- Pazar gözlemi: 10366
- Brier: 0.16849786924119242
- Log-loss: 0.49087321923560967
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7389542735867258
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

### Kantitatif İnceleme ve Eleştiri Raporu

Bu rapor, sağlanan **QUANTITATIVE RISK ENGINE V8.0** verileri doğrultusunda incelenmiş olup, sistem performansının ve veri kalitesinin teknik bir değerlendirmesini içermektedir.

#### 1. Veri Kalitesi ve Eşleşme Durumu Analizi
* **Minimum Veri Kalitesi Eşiği:** Rapor metninde belirtilen ve otoriter olan eşik **80/100** seviyesindedir. Analiz edilen maçlar arasında bu eşiğin altında kalan örnekler (örneğin *Bengaluru U21 - FC Madras U21* (76/100), *Meiji IM University Women - Shūnan University Women* (69/100) vb.) sistem tarafından "Veri Kalitesi Yetersiz" gerekçesiyle filtrelenmiş ve işleme alınmamıştır. Bu durum, risk motorunun katı veri kalitesi kurallarını başarıyla uyguladığını göstermektedir.
* **iddaa.com Entegrasyonu ve Fiyat Paritesi:** Doğrudan iddaa.com akışı üzerinden değerlendirilen 828 gelecek fik
stürden yalnızca 6 tanesinin fiyatı kesin fikstürle eşleşmiştir (%0.7 oranında fiyatlandırma kapsamı). MBS=1 uygun 22 etkinlikten 6'sında tam kimlik eşleşmesi sağlanmış ve fiyat paritesi **DOĞRULANDI** olarak işaretlenmiştir. Eşleşmeyen ligler arasında *2.Basketball Bundesliga ProA*, *AFC Champions League Elite*, *Australia A-League* gibi popüler organizasyonların yer alması, API kapsam genişletilmesi gereken alanları işaret etmektedir.

#### 2. Model Olasılıkları ve Bahis Filtreleri
* **Güvenlik Kapıları ve Filtreler:** Sistemdeki tüm analiz edilen maçlar (örneğin *Machida Zelvia - Kashiwa Reysol*, *Sanfrecce Hiroshima - Gamba Osaka*, *Washington Wizards - Toronto Raptors* vb.) **ODDS_REQUIRED**, **NO_POSITIVE_EXPECTED_VALUE** veya **BELOW_MINIMUM_CONFIDENCE** filtrelerine takılmıştır.
* **Pozitif EV Durumu:** Bahis filtresi denetiminde, olasılıkların ve oranların matematiksel olarak pozitif Beklenen Değer (Expected Value - EV) üretmediği tespit edilmiştir. Örneğin, *Machida Zelvia - Kashiwa Reysol* maçındaki `under_3_5` marketi için olası olasılık %76.1 görünmesine rağmen, oran (1.16) üzerinden hesaplanan EV değeri `-0.1169` (negatif) olarak gerçekleşmiştir.

#### 3. Sistem Kararı ve Öneriler
* **Bahis Önerisi:** Raporun *Oynanabilir bahis adayı kontrolü* bölümünde net bir şekilde belirtildiği üzere, **bu çalıştırmada bütün güvenlik kapılarını geçen ve pozitif EV sunan hiçbir aday bulunmamaktadır.** Sistem kesinlikle bahis önermemektedir.
* **İstatistiksel Performans Göstergeleri:** Toplam 699 sonuçlandırılmış tahmin üzerinden yapılan değerlendirmede Brier skoru **0.1684**, Log-loss değeri ise **0.4908** olarak raporlanmıştır. 0.5 eşiğindeki ikili pazar sınıflandırma doğruluğu ise **%73.89** seviyesindedir.

*Not: Yapay zeka yorumları yalnızca istatistiksel verilerin okunması ve sunulmasından ibarettir; hiçbir şekilde kazanç veya kâr garantisi teşkil etmez.*

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
