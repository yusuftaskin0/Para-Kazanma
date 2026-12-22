# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T15:22:02.577086+00:00
- Futbol fikstürü: 703
- Basketbol fikstürü: 252
- Analize uygun maç: 14
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T15:21:13.257080+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 11
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 0
- Zaten kayıtlı olduğu için atlanan: 943
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=7000000, Stres testi=3500000, Bootstrap=700000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 1

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 943
- BELOW_MINIMUM_CONFIDENCE: 8
- NO_POSITIVE_EXPECTED_VALUE: 5
- ODDS_REQUIRED: 929
- VALUE_CANDIDATE_REVIEW: 1
- Adaylar yalnızca rapor üretildiği anda 15 dakikadan yeni fiyatla listelenir; kupon öncesi iddaa.com'da fiyat ve MBS yeniden doğrulanmalıdır:
- football | Inter Milan - Lazio | btts_yes | MBS=1 | P=74.5% | oran=1.35 | EV/birim=0.0061 | MC=74.5% | stres=74.2% | bootstrap=73.8% | bootstrap %95 aralığı=65.3%–81.2% | kalite=95 | 2026-12-22T20:00:00+00:00 | oran yakalama=2026-12-22T15:21:13.257080+00:00 | son geçerlilik=2026-12-22T15:36:13.257080+00:00

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 14/954 fikstür fiyatlandı; 307 etkinlik döndü; 14 tam kimlik eşleşmesi; 266 MBS=1 olmadığı için atlandı; 0 gerçek takım adı uyuşmazlığı; 9 etkinlikte aynı saatte SportScore fikstürü yok; 18 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 21 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball D2', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 0
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 1
- Toplam kabul edilen tamamlanmış kayıt: 1
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 1
- Başlama zamanı geçmiş bekleyen tahmin: 73
- Sağlayıcıdan alınan ham kayıt: 773
- Tamamlanmış sonuç olarak kabul edilen: 1
- Tahminle eşleşen maç: 1
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 72
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 72

### Football
- Başlamış bekleyen tahmin: 49
- Ham sonuç kaydı: 373
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 373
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
- Sonucu bulunmayan geçmiş tahmin: 48
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 48
- Bu sporda yeni sonuçlandırılan tahmin: 1
- Detay araması denemesi: 62
- Detay aramasıyla doğrulanan: 1
- Tamamlanmamış/geçersiz detay yanıtı: 42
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
- Başlamış bekleyen tahmin: 24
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
- Sonucu bulunmayan geçmiş tahmin: 24
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 24
- Bu sporda yeni sonuçlandırılan tahmin: 0
- Detay araması denemesi: 41
- Detay aramasıyla doğrulanan: 0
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
- Toplam sonuçlandırılmış tahmin: 647
- Pazar gözlemi: 9598
- Brier: 0.16582357104110282
- Log-loss: 0.4831299334479863
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7417170243800791
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

### Kantitatif Risk İncelemesi ve Veri Kalitesi Değerlendirmesi

Rapor metninde yer alan tüm hesaplamalar, olasılıklar, filtre durumları ve veri kalitesi puanları doğrudan sistem tarafından üretilmiş olup, aşağıda istatistiksel kanıtlar ve AI yorumları bağlamında incelenmiştir:

#### 1. Veri Kalitesi ve Eşik Uyumluluğu
* **Yetkili Eşik Değeri:** Rapor genelinde uygulanan ve değiştirilemez olan minimum veri kalitesi eşiği **80/100**'dür.
* **Eşik Altı Veriler:** Örneğin, *Kiko FC - Team dn1m1ghovkxmoep* (65/100), *KOZAF - ASK Kourittenga* (75/100), *Bengaluru U21 - FC Madras U21* (76/100) ve *SSD Ottavia - Campus Eur 1960* (56/100) gibi maçlar belirlenen 80/100 eşiğinin altında kaldığı için **Veri Kalitesi Yetersiz** gerekçesiyle analiz dışı bırakılmıştır. Bu durum, veri kalitesi denetim mekanizmasının kuralına uygun çalıştığını göstermektedir.

#### 2. Fiyatlandırma ve Piyasa Eşleşmesi
* **iddaa.com Entegrasyonu:** Raporda değerlendirilen 954 gelecek fikstür içerisinden yalnızca **14** adedi için doğrudan iddaa.com akışından kesin maç/pazar eşleşmesi sağlanabilmiştir (%1.5 oran fiyatlandırma kapsamı). 
* **MBS Kriteri:** Fiyatlanan etkinliklerin önemli bir kısmı MBS=1 koşulunu sağlamadığı için filtrelenmiş; yalnızca uygun olanlar güncel oranlar üzerinden işleme alınmıştır.
* **Fiyat Paritesi:** iddaa.com fiyat paritesi sistem tarafından **DOĞRULANDI** olarak raporlanmıştır.

#### 3. İstatistiksel Kanıtlar vs. AI Yorumları
* **Model Çıktıları:** Raporda sunulan olasılık dağılımları (örneğin *Sporting Braga - Viseu* için ev sahibi galibiyeti %47.15, beraberlik %24.56, deplasman galibiyeti %28.30) ve Monte Carlo / Bootstrap simülasyon aralıkları tamamen matematiksel/algoritmik modellerin (Poisson dağılımı temelli) ürünüdür.
* **Beklenen Değer (EV) Filtreleri:** 
  * *Inter Milan - Lazio* karşılaşmasında `btts_yes` pazarı için olasılık %74.52, oran 1.35 ve EV +0.0061 olarak hesaplanmış; bu maç **VALUE_CANDIDATE_REVIEW** kategorisinde oynanabilir tek aday olarak listelenmiştir.
  * Diğer birçok maçta ise `NO_POSITIVE_EXPECTED_VALUE` veya `BELOW_MINIMUM_CONFIDENCE` filtreleri nedeniyle bahis adaylığı onaylanmamıştır.
* **AI Sınırları:** Sunulan bu veriler ve olasılık hesaplamaları hiçbir surette **bahis kazancı garantisi** teşkil etmez. AI çıktıları yalnızca mevcut sayısal verilerin yorumlanmasından ibarettir; asla Python raporundaki hesaplamaları veya oranları değiştirmez.

---
*Not: Bu inceleme yalnızca rapordaki deterministik verileri ve kural setlerini baz almaktadır. Kupon oluşturmadan
 önce güncel iddaa.com oranlarının ve MBS şartlarının manuel olarak tekrar teyit edilmesi gerekmektedir.*

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
