# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T15:11:48.356380+00:00
- Futbol fikstürü: 719
- Basketbol fikstürü: 252
- Analize uygun maç: 30
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T15:10:26.916305+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 11
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 16
- Zaten kayıtlı olduğu için atlanan: 927
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=15000000, Stres testi=7500000, Bootstrap=1500000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 33

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 943
- BELOW_MINIMUM_CONFIDENCE: 8
- NO_POSITIVE_EXPECTED_VALUE: 5
- ODDS_REQUIRED: 929
- VALUE_CANDIDATE_REVIEW: 1
- Adaylar yalnızca rapor üretildiği anda 15 dakikadan yeni fiyatla listelenir; kupon öncesi iddaa.com'da fiyat ve MBS yeniden doğrulanmalıdır:
- football | Inter Milan - Lazio | btts_yes | P=74.5% | oran=1.35 | EV/birim=0.0061 | MC=74.5% | stres=74.2% | bootstrap=73.8% | bootstrap %95 aralığı=65.3%–81.2% | kalite=95 | 2026-12-22T20:00:00+00:00 | oran yakalama=2026-12-22T15:10:26.916305+00:00 | son geçerlilik=2026-12-22T15:25:26.916305+00:00

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 14/954 fikstür fiyatlandı; 307 etkinlik döndü; 14 tam kimlik eşleşmesi; 266 MBS=1 olmadığı için atlandı; 0 gerçek takım adı uyuşmazlığı; 9 etkinlikte aynı saatte SportScore fikstürü yok; 18 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 21 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball D2', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 16
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 17
- Toplam kabul edilen tamamlanmış kayıt: 33
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 33
- Başlama zamanı geçmiş bekleyen tahmin: 106
- Sağlayıcıdan alınan ham kayıt: 757
- Tamamlanmış sonuç olarak kabul edilen: 33
- Tahminle eşleşen maç: 33
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 73
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 73

### Football
- Başlamış bekleyen tahmin: 80
- Ham sonuç kaydı: 357
- Bekleyen tahminlerle kesin eşleşen ham aday: 16
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 341
- Sonuç akışında kabul edilen tamamlanmış sonuç: 16
- Detay sorgusuyla eklenen tamamlanmış sonuç: 15
- Toplam kabul edilen tamamlanmış sonuç: 31
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 31
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 31
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 49
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 49
- Bu sporda yeni sonuçlandırılan tahmin: 31
- Detay araması denemesi: 77
- Detay aramasıyla doğrulanan: 15
- Tamamlanmamış/geçersiz detay yanıtı: 43
- Maç kimliği uyuşmazlığı: 6
- Detay isteği hatası: 13
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "provider_away": "Vitoria SC (W)", "provider_competition": "Portugal Campeonato Nacional Feminino", "provider_home": "Braga Women", "provider_id": "8yomo4hykg4xq0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 26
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
- Sonucu bulunmayan geçmiş tahmin: 24
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 24
- Bu sporda yeni sonuçlandırılan tahmin: 2
- Detay araması denemesi: 43
- Detay aramasıyla doğrulanan: 2
- Tamamlanmamış/geçersiz detay yanıtı: 38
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
- Toplam sonuçlandırılmış tahmin: 646
- Pazar gözlemi: 9584
- Brier: 0.16577420582951008
- Log-loss: 0.4829950023424527
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7417570951585977
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

# QUANTITATIVE RISK ENGINE V8.0 - İNCELEME VE KRİTİK RAPORU

Sunulan veriler, oranlar, hesaplamalar ve Python raporu üzerinde yapılan kritik inceleme aşağıdadır. Rapor kurallarına tam olarak uyulmuş olup, herhangi bir veri veya hesaplama değiştirilmemiştir.

---

## 1. Veri Kalitesi ve Eşik Uyumluluğu
- **Otoriter Minimum Veri Kalitesi Eşiği:** 80/100 (Rapor metaverisinde belirtilen bu değer değiştirilmemiştir).
- **Veri Kalitesi Durumu:** Analiz edilen ve değer üretilen maçların büyük çoğunluğu (örneğin Sporting Braga - Viseu, Inter Milan - Lazio, vb.) **95/100** veri kalitesi puanına sahiptir ve 80/100 eşiğini güvenli bir şekilde aşmaktadır.
- **Yetersiz Kalite Filtresi:** Rapor içerisinde 80 puanın altında kalan (Örn: *Kiko FC - Team dn1m1ghovkxmoep* - 65/100, *KOZAF - ASK Kourittenga* - 75/100, vb.) fikstürler, kural gereği "VERİ KALİTESİ YETERSİZ" kararıyla otomatik olarak dışarıda bırakılmıştır.

## 2. İddaa.com Entegrasyonu ve Fiyat Paritesi
- **Oran Durumu:** Doğrudan iddaa.com akışı üzerinden 954 gelecek fikstürden 14'ü fiyatlandırılmıştır (%1.5 oran). Yalnızca kesin maç ve pazar eşleşmeleri dikkate alınmıştır.
- **Fiyat Paritesi:** `DOĞRULANDI` olarak raporlanmıştır.
- **MBS Kısıtı:** 266 etkinlik, MBS=1 kriterini sağlamadığı için fiyatlandırma dışı kalmıştır.

## 3. Bahis Filtreleri ve İstatistiksel Dağılım
Rapor, matematiksel beklenti (EV) ve olasılık hesaplamalarına dayanarak şu filtreleme kategorilerini kullanmıştır:
- **BELOW_MINIMUM_CONFIDENCE:** Güven eşiğinin altında kalan seçimler.
- **NO_POSITIVE_EXPECTED_VALUE:** Beklenen değeri (EV) pozitif olmayan seçimler.
- **ODDS_REQUIRED:** Güncel iddaa oranı bulunmayan veya eşleşmeyen maçlar (929 adet).
- **VALUE_CANDIDATE_REVIEW (Oynanabilir Bahis Adayı):** 
  - Maç: **Inter Milan - Lazio** (Futbol)
  - Pazar: `btts_yes` (Karşılıklı Gol Var)
  - Model Olasılığı: **74.5%** (`0.7453`)
  - Oran: **1.35**
  - Beklenen Değer (EV): **+0.0061** (`0.006129`)
  - Simülasyon Kontrolleri: Monte Carlo (MC): %74.5, Stres Testi: %74.2, Bootstrap: %73.8 (Güven Aralığı: %65.3 – %81.2)
  - Veri Kalitesi: 95/100

## 4. Model Uyarıları ve Kısıtlar (İstatistiksel Kanıt)
Raporda açıkça belirtilen model varsayımları ve istatistiksel sınırlar dikkate alınmalıdır:
1. Gol oranları, takımların attığı gol ve rakiplerin yediği gol ortalamalarının eşit ağırlıklı birleşimidir.
2. Lig ortalaması, xG (beklenen gol), kadro/sakatlık raporları ve rakip gücü düzeltmeleri bu temel sürümde yer almamaktadır.
3. Poisson varsayımı ve 12 gol dağılım sınırı model belirsizliği barındırır.
4. Basketbol analizlerinde standart sapma eksikse temkinli %10/8 sayı tabanı kullanılır ve normal dağılım yaklaşımı (sabit 2.5 sayı saha avantajı ile) baz alınır.

---

> **Sonuç ve Hatırlatma:** Yapılan bu inceleme yalnızca rapordaki verilerin ve hesaplamaların matematiksel tutarlılığını doğrular. AI yorumları asla bir kazanç garantisi teşkil etmez; spor müsabakaları doğası gereği yüksek varyans ve belirsizlik içerir. Kupon oluşturulmadan önce iddaa.com üzerindeki güncel oranların ve MBS kurallarının tekrar kontrol edilmesi gerekmektedir.

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
