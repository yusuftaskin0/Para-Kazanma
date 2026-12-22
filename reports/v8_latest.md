# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T21:13:36.595137+00:00
- Futbol fikstürü: 675
- Basketbol fikstürü: 181
- Analize uygun maç: 6
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T21:13:03.273281+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 11
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 0
- Zaten kayıtlı olduğu için atlanan: 818
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=3000000, Stres testi=1500000, Bootstrap=300000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 5

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 818
- BELOW_MINIMUM_CONFIDENCE: 2
- NO_POSITIVE_EXPECTED_VALUE: 4
- ODDS_REQUIRED: 812
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 6/829 fikstür fiyatlandı; 224 etkinlik döndü; 6 tam kimlik eşleşmesi; 202 MBS=1 olmadığı için atlandı; 22 MBS=1 etkinlikten 6 tam kimlik eşleşmesi; 0 gerçek takım adı uyuşmazlığı; 6 etkinlikte aynı saatte SportScore fikstürü yok; 10 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 9 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League', 'Australia W-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 0
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 5
- Toplam kabul edilen tamamlanmış kayıt: 5
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 5
- Başlama zamanı geçmiş bekleyen tahmin: 160
- Sağlayıcıdan alınan ham kayıt: 800
- Tamamlanmış sonuç olarak kabul edilen: 5
- Tahminle eşleşen maç: 5
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 155
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 155

### Football
- Başlamış bekleyen tahmin: 55
- Ham sonuç kaydı: 400
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 400
- Sonuç akışında kabul edilen tamamlanmış sonuç: 0
- Detay sorgusuyla eklenen tamamlanmış sonuç: 3
- Toplam kabul edilen tamamlanmış sonuç: 3
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 3
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 3
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 52
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 52
- Bu sporda yeni sonuçlandırılan tahmin: 3
- Detay araması denemesi: 20
- Çalıştırma başına detay sorgu bütçesi: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 35
- Detay aramasıyla doğrulanan: 3
- Tamamlanmamış/geçersiz detay yanıtı: 12
- Maç kimliği uyuşmazlığı: 3
- Detay isteği hatası: 2
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "4wyrn4hyeo56q86", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "9a397b9a95f7259dbd466c219c5536c691bf37bc9ec0e5edc612c58ba9af96e3", "provider_away": "LD Alajuelense", "provider_competition": "Costa Rica Primera Division", "provider_home": "CS Cartagines", "provider_id": "4wyrn4hyeo56q86", "provider_time": "2026-12-27T02:00:00+00:00", "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "dj2ryohlwy8jq1z", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "fe08fec9cab2318fce3f7b64de06bf88119310ce8310e1d90dd6d707842f930c", "provider_away": "Fulham U21", "provider_competition": "English U21 Premier League", "provider_home": "Sunderland U21", "provider_id": "dj2ryohlwy8jq1z", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-21T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "3glrw7h4133eqdy", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "4689ecd9d079a9aa6f01751d264139a88c010490ac0291e14a80dbe04c490740", "provider_away": "Al-Wahda Damascus", "provider_competition": "Syrian Premier League", "provider_home": "Tishreen SC", "provider_id": "3glrw7h4133eqdy", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T13:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 105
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
- Sonucu bulunmayan geçmiş tahmin: 103
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 103
- Bu sporda yeni sonuçlandırılan tahmin: 2
- Detay araması denemesi: 20
- Çalıştırma başına detay sorgu bütçesi: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 85
- Detay aramasıyla doğrulanan: 2
- Tamamlanmamış/geçersiz detay yanıtı: 18
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 0
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "x7lm73t36ogzr2w", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "33fe0e676bfd48d26435620ef89b18aa61c439fee7726a3be6db18fde14f5864", "provider_away": "Spirou Charleroi", "provider_competition": "BNXT", "provider_home": "Kangoeroes Mechelen", "provider_id": "x7lm73t36ogzr2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_376143", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "df81052d3008b576f961705ed7c70b518665c28e3c7b25b0ba8c1d21f68ce891", "provider_away": "Western Kentucky Hilltoppers", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "Tulane Green Wave", "provider_id": "cbbd_376143", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T17:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cbbd_376118", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "f53ef51995c45778bfab5b91f7b783ca402c7f872c25e23f89812e24e45882a4", "provider_away": "Fairfield Stags", "provider_competition": "NCAA Division I Men's Basketball", "provider_home": "New Hampshire Wildcats", "provider_id": "cbbd_376118", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4jwq25tz23p3q0v", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "fee30f488b681fb39a26806ada727c36e7cbcc4c9011e990b25d33d087b7e0ea", "provider_away": "Paderborn Baskets", "provider_competition": "2.Basketball Bundesliga ProA", "provider_home": "ETB Miners", "provider_id": "4jwq25tz23p3q0v", "provider_scores": {"away": "33", "home": "38"}, "provider_time": "2026-12-22T18:30:00+00:00", "score_keys": [], "status": "live", "status_text": "Half time"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "kk-madzari-vs-bc-strumica-2005", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "24315f777e86c4273688c6a942ca79f89389e44137b1811645da885a7d9a0b91", "provider_away": "KK Madzari", "provider_competition": "Macedonian First League", "provider_home": "BC Strumica 2005", "provider_id": "k82re8t073gkrep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-20T16:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "To be determined"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 688
- Pazar gözlemi: 10202
- Brier: 0.16818319648211394
- Log-loss: 0.4897678671977008
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.73897275044109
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

Sunulan **QUANTITATIVE RISK ENGINE V8.0** raporunun kritik bir incelemesi aşağıdadır. Raporun verileri ve kısıtlamaları tam olarak korunmuştur; herhangi bir skor, oran, simülasyon veya veri değiştirilmemiştir.

### 1. Veri Kalitesi ve Eşik Denetimleri
* **Minimum Veri Kalitesi Eşiği:** Raporda zorunlu tutulan ve değiştirilemeyen eşik **80/100**'dür. Bu eşiğin altında kalan bazı maçlar (örneğin *Bengaluru U21 - FC Madras U21* (76/100), *Meiji IM University Women - Shūnan University Women* (69/100), *SSD Ottavia - Campus Eur 1960* (56/100) vb.) sistem tarafından "VERİ KALİTESİ YETERSİZ" gerekçesiyle filtrelenmiştir.
* **Minimum Model Olasılığı Eşiği:** Sistem genelinde aranan olasılık tabanı **70%** seviyesindedir.

### 2. iddaa.com Entegrasyonu ve Fiyat Paritesi
* **Akış Durumu:** Doğrudan iddaa.com akışından gelen verilere göre, SportScoredaki 829 gelecek fikstürün yalnızca **%0.7**'si (6/22 MBS=1 etkinliğin fiyatı kesin fikstürle eşleşti, bu oran toplam fikstüre oranla **27.3%**'tür) fiyatlandırılabilmiştir.
* **Fiyat Paritesi:** `iddaa.com fiyat paritesi: DOĞRULANDI` olarak raporda teyit edilmiştir.
* **Eşleşmeyen Lig Örnekleri:** Sistemle tam kimlik eşleşmesi sağlanamayan veya kapsam dışı kalan ligler arasında *2.Basketball Bundesliga ProA*, *AFC Champions League Elite*, *Albanian Division 1*, *Australian A-League/W-League* gibi organizasyonlar yer almaktadır.

### 3. Bahis Filtreleri ve Beklenen Değer (EV) Analizi
* Raporda analiz edilen ve güncel oranlarla yeniden işlenen karşılaşmaların tamamı (örneğin *Machida Zelvia - Kashiwa Reysol*, *Sanfrecce Hiroshima - Gamba Osaka*, *Shimizu S-Pulse - Kashima Antlers*, *Washington Wizards - Toronto Raptors*, *Zalgiris Kaunas - Valencia* vb.) **NO_POSITIVE_EXPECTED_VALUE** veya **BELOW_MINIMUM_CONFIDENCE** filtrelerine takılmıştır.
* **Oynanabilir Bahis Adayı:** Tüm güvenlik kapılarından (MBS=1, fiyat paritesi, güncellik, veri kalitesi $\ge 80$, model/MC/stres/bootstrap olasılıkları $\ge 70\%$) geçen **pozitif-EV adayı bulunmamaktadır**. Sistem bu çalıştırmada herhangi bir bahis önermemektedir.

### 4. Performans ve Model Metrikleri
* **Toplam Sonuçlandırılmış Tahmin:** 688
* **B
rier Skoru:** 0.16818
* **Log-loss:** 0.48977
* **İkili Pazar Sınıflandırma Doğruluğu (0.5 eşiğinde):** %73.90
* **Model Uyarıları:** Poisson varsayımları, 12 gol dağılım sınırı, standart sapma varsayımları ve temel skor/rakip yenen gol ortalamalarının eşit ağırlıklı birleştirilmesi gibi model kısıtları raporda açıkça belirtilmiştir; bu durum model belirsizliği taşımaktadır.

> *Kritik Not:* Yapay zeka çıktıları yalnızca yorum niteliğindedir; hesaplamaları, seçimleri veya Python motoru sonuçlarını asla değiştirmez. Hiçbir koşulda betting kârı veya kesin kazanç garanti edilmez.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
