# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T19:25:12.120269+00:00
- Futbol fikstürü: 672
- Basketbol fikstürü: 185
- Analize uygun maç: 11
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T19:24:36.563587+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 7
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 2
- Zaten kayıtlı olduğu için atlanan: 848
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=5500000, Stres testi=2750000, Bootstrap=550000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 1

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 850
- BELOW_MINIMUM_CONFIDENCE: 4
- NO_POSITIVE_EXPECTED_VALUE: 4
- ODDS_REQUIRED: 841
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 1
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 9/857 fikstür fiyatlandı; 248 etkinlik döndü; 9 tam kimlik eşleşmesi; 221 MBS=1 olmadığı için atlandı; 27 MBS=1 etkinlikten 9 tam kimlik eşleşmesi; 0 gerçek takım adı uyuşmazlığı; 6 etkinlikte aynı saatte SportScore fikstürü yok; 12 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 12 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League', 'Australia W-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 0
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 1
- Toplam kabul edilen tamamlanmış kayıt: 1
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 1
- Başlama zamanı geçmiş bekleyen tahmin: 133
- Sağlayıcıdan alınan ham kayıt: 800
- Tamamlanmış sonuç olarak kabul edilen: 1
- Tahminle eşleşen maç: 1
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 132
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 132

### Football
- Başlamış bekleyen tahmin: 45
- Ham sonuç kaydı: 400
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 400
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
- Sonucu bulunmayan geçmiş tahmin: 45
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 45
- Bu sporda yeni sonuçlandırılan tahmin: 0
- Detay araması denemesi: 20
- Çalıştırma başına detay sorgu bütçesi: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 25
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 16
- Maç kimliği uyuşmazlığı: 2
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
- Başlamış bekleyen tahmin: 88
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
- Sonucu bulunmayan geçmiş tahmin: 87
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 87
- Bu sporda yeni sonuçlandırılan tahmin: 1
- Detay araması denemesi: 20
- Çalıştırma başına detay sorgu bütçesi: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 68
- Detay aramasıyla doğrulanan: 1
- Tamamlanmamış/geçersiz detay yanıtı: 19
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "pxwrx5tx4z19qyk", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ce28ec797f14afe8356f72f35d29c50ec6f57ddfac10161a21c20e829e80050d", "provider_away": "Killester Dublin", "provider_competition": "Basketball Ireland", "provider_home": "Eanna", "provider_id": "pxwrx5tx4z19qyk", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "y39mp4t0l3gemoj", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ba21c9b167dafdd399d1847a2b20f418694f3c68ab1788768ab09494016b88b1", "provider_away": "Generali Okapi Aalstar", "provider_competition": "BNXT", "provider_home": "Kortrijk", "provider_id": "y39mp4t0l3gemoj", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-20T14:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_373256", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "5ca8c02284e67f85a56d4f99195230bc5a5392182c4a925cf53613d2aeaa88fe", "provider_away": "Charleston Southern Buccaneers", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "IU Indianapolis Jaguars", "provider_id": "cbbd_373256", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T17:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_376118", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "f53ef51995c45778bfab5b91f7b783ca402c7f872c25e23f89812e24e45882a4", "provider_away": "Fairfield Stags", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "New Hampshire Wildcats", "provider_id": "cbbd_376118", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "dj2ry7teog3lr1z", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "536efe060a9d5fa7004ffe29732b97f3e471b0f0a129b80a683f2425c6d70194", "provider_away": "Mallorca W", "provider_competition": "Liga Femenina de Baloncesto", "provider_home": "Estudiantes Women", "provider_id": "dj2ry7teog3lr1z", "provider_scores": {"away": "41", "home": "36"}, "provider_time": "2026-12-22T18:30:00+00:00", "score_keys": [], "status": "live", "status_text": "Half time"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 680
- Pazar gözlemi: 10082
- Brier: 0.16763524898040358
- Log-loss: 0.48836810522346774
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7398333663955564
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

Bu rapor, *Quantitative Risk Engine V8.0/V8.0.0* tarafından üretilen deterministik veriler, oran akışları ve model çıktılarını içermektedir. Raporun sunduğu istatistiksel veriler, filtreleme mekanizmaları ve performans metrikleri aşağıda tarafsız ve eleştirel bir bakış açısıyla değerlendirilmiştir.

---

### 1. Veri Kalitesi ve Eşleştirme Performansı
* **Yetkili Eşik Değeri:** Minimum veri kalitesi eşiği **80/100** olarak belirlenmiştir. Rapor genelinde analize alınan maçların (örneğin Inter Milan - Lazio, Sporting CP - Estoril, Virtus Bologna - Real Madrid vb.) veri kalitesi **95/100** seviyesinde raporlanarak bu eşiğin üzerine çıkmıştır. Buna karşılık, *Meiji IM University Women - Shūnan University Women* (69/100), *SSD Ottavia - Campus Eur 1960* (56/100) gibi bazı karşılaşmalar kalite eşiğinin altında kalarak sistem tarafından engellenmiştir.
* **iddaa.com Entegrasyonu ve Fiyat Paritesi:** 
  * Doğrudan iddaa.com akışında değerlendirilen 857 gelecek fikstürden yalnızca **9 adedinin** (33.3% MBS=1 etkinliği içerisinde) kesin fikstürle eşleştiği belirtilmiştir. 
  * Fiyat paritesi *DOĞRULANDI* olarak işaretlenmiştir. Ancak eşleşme oranının düşük olması (857 maçtan sadece 9'unun fiyatlanabilmesi), veri akış genişliği ve lig kapsamı açısından sistemin dar bir havuzda işlem yaptığını göstermektedir.
  * *Eşlenmeyen ligler* arasında önde gelen lig gruplarının (örn. *Australia A-League*, *AFC Champions League Elite*) yer alması, modelin kapsam dışı bıraktığı alanların genişliğine işaret etmektedir.

### 2. Bahis Filtreleme ve Beklenen Değer (EV) Analizi
* **Güvenlik Kapıları ve Filtreler:** Rapor, model olasılıkları, simülasyon tutarlılıkları (Monte Carlo, stres testi, bootstrap) ve oran geçerlilik süreleri (15 dakika sınırı) gibi katı güvenlik katmanları kullanmaktadır.
* **Pozitif EV Adayı Durumu:** 
  * Analiz edilen maçlar arasında *VALUE_CANDIDATE_REVIEW* filtresine takılan örnekler olsa da (örneğin Inter Milan - Lazio maçında *over_2_5* pazarı için EV = 0.0018), sistem genelinde **tüm güvenlik kapılarını geçen ve pozitif beklenen değere (EV > 0) sahip oynanabilir bir bahis adayı bulunamamıştır**.
  * Çoğu maç *ODDS_REQUIRED*, *BELOW_MINIMUM_CONFIDENCE*, veya *NO_POSITIVE_EXPECTED_VALUE* filtreleri nedeniyle elenmiştir.
  * *Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yoktur; sistem/bahis önerilmemektedir.*

### 3. Model Güvenilirliği ve Sınırlamalar
Rapor içerisindeki model uyarıları, sistemin metodolojik sınırlarını açıkça ortaya koymaktadır:
* **Futbol Modelleri:** Gol oranlarının, takımların attığı goller ile rakiplerin yediği gol ortalamalarının eşit ağırlıklı birleşimiyle üretildiği; xG (beklenen gol), kadro/sakatlık, lig ortalamaları ve rakip gücü düzeltmelerinin bu temel sürümde yer almadığı, Poisson varsayımı ile 12 gol dağılım sınırı nedeniyle model belirsizliği taşıdığı açıkça belirtilmiştir.
* **Basketbol Modelleri:** Skor ortalamaları ve rakip izin verilen sayı ortalamalarının eşit ağırlıkla birleştirildiği; standart sapma eksikliğinde %10/8 tabanlı varsayımların kullanıldığı ve normal dağılım yaklaşımı ile sabit 2.5 sayı saha avantajı varsayıldığı vurgulanmıştır. Uzatma, tempo ve sakatlık gibi dinamik faktörler temel sürümde bulunmamaktadır.

### 4. Performans ve Doğrulama Metrikleri
* **Geçmiş Performans:** Toplam 680 sonuçlandırılmış tahmin üzerinden hesaplanan **Brier skoru 0.1676**, **Log-loss ise 0.4884** olarak raporlanmıştır. 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu **%73.98** seviyesindedir. Bu istatistiksel göstergeler, modelin genel sınıflandırma başarısının temel düzeyde tutarlı olduğunu, ancak bunun doğrudan karlı bahis önerilerine dönüşmediğini göstermektedir.
* **Nitelikli Öneri Başarısı:** Sıkı filtreleme kuralları gereği, tüm kapıları geçen nitelikli öneri sayısının 0 olması nedeniyle ROI ve net birim hesaplamaları *HESAPLANAMADI* olarak bırakılmıştır. Bu durum, sistemin risk yönetiminde spekülasyona yer vermediğini doğrulamaktadır.

---

### Sonuç ve Yasal Uyarı Ayrımı
* **Statistiki Kanıt:** Yukarıdaki veriler tamamen raporda üretilen deterministik metrikleri, Brier/Log-loss skorlarını ve filtre çıktılarını yansıtmaktadır.
* **AI Yorumu:** Sistem filtreleri gereği hiçbir maç için pozitif EV ile onaylanmış bir bahis önerisi sunulmamıştır. Model çıktıları ve olasılık hesaplamaları (örneğin Inter Milan - Lazio veya Virtus Bologna - Real Madrid maçlarındaki olasılık dökümleri) kesin sonuç garantisi veya yatırım tavsiyesi niteliği taşımaz; yalnızca kantitatif birer risk simülasyonu verisidir.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
