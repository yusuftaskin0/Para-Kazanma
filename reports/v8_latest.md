# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-22T15:32:25.124432+00:00
- Futbol fikstürü: 702
- Basketbol fikstürü: 252
- Analize uygun maç: 14
- Minimum veri kalitesi eşiği: 80/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-22T15:31:39.734238+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- iddaa.com fiyat paritesi: DOĞRULANDI
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 9
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 0
- Zaten kayıtlı olduğu için atlanan: 940
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Simülasyon toplamları: Monte Carlo=7000000, Stres testi=3500000, Bootstrap=700000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 2

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 940
- BELOW_MINIMUM_CONFIDENCE: 8
- NO_POSITIVE_EXPECTED_VALUE: 5
- ODDS_REQUIRED: 926
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 1
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 14/949 fikstür fiyatlandı; 305 etkinlik döndü; 14 tam kimlik eşleşmesi; 265 MBS=1 olmadığı için atlandı; 0 gerçek takım adı uyuşmazlığı; 9 etkinlikte aynı saatte SportScore fikstürü yok; 17 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 21 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Adriatic Basketball D2', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-15 → 2026-12-22
- Sonuç akışından kabul edilen tamamlanmış kayıt: 0
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 2
- Toplam kabul edilen tamamlanmış kayıt: 2
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 2
- Başlama zamanı geçmiş bekleyen tahmin: 75
- Sağlayıcıdan alınan ham kayıt: 776
- Tamamlanmış sonuç olarak kabul edilen: 2
- Tahminle eşleşen maç: 2
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 73
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 73

### Football
- Başlamış bekleyen tahmin: 50
- Ham sonuç kaydı: 376
- Bekleyen tahminlerle kesin eşleşen ham aday: 0
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 376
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
- Sonucu bulunmayan geçmiş tahmin: 48
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 48
- Bu sporda yeni sonuçlandırılan tahmin: 2
- Detay araması denemesi: 62
- Detay aramasıyla doğrulanan: 2
- Tamamlanmamış/geçersiz detay yanıtı: 41
- Maç kimliği uyuşmazlığı: 7
- Detay isteği hatası: 12
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "provider_away": "Vitoria SC (W)", "provider_competition": "Portugal Campeonato Nacional Feminino", "provider_home": "Braga Women", "provider_id": "8yomo4hykg4xq0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 25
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
- Sonucu bulunmayan geçmiş tahmin: 25
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 25
- Bu sporda yeni sonuçlandırılan tahmin: 0
- Detay araması denemesi: 42
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 39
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
- Toplam sonuçlandırılmış tahmin: 649
- Pazar gözlemi: 9626
- Brier: 0.16597435070265437
- Log-loss: 0.4835455868972973
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.741429461874091
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- 10 tahminlik erken uyarı penceresi hazır: True

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

### Kapsamlı Sportif ve İstatistiksel Değerlendirme Raporu

* **Rapor Tarihi / Zamanı:** 2026-12-22T15:32:25.124432+00:00
* **Veri Kalitesi Eşiği:** 80/100 (Metodolojik Otoriter Eşik)
* **Model Olasılık Eşiği:** %70
* **Fiyatlandırma Durumu:** Doğrudan iddaa.com akışı aktif (949 fikstürden 14'ü fiyatlandırıldı - %1.5). iddaa.com fiyat paritesi **DOĞRULANDI**.

---

### 1. Veri Kalitesi ve Eşleşme Teşhisi Özeti
Rapor kapsamında taranan 949 gelecek fikstür içerisinde iddaa.com ile birebir eşleşme sağlayan 14 etkinlik bulunmuştur. 265 etkinlik ise MBS=1 şartını sağlamadığı için filtre dışı bırakılmıştır. Sistem genelinde minimum veri kalitesi eşiği **80/100** olarak uygulanmış olup, bu eşiğin altında kalan (örneğin *Bengaluru U21 - FC Madras U21* - 76/100, *SSD Ottavia - Campus Eur 1960* - 56/100 gibi) karşılaşmalar analiz dışı tutulmuştur.

---

### 2. Öne Çıkan Maç Analizleri ve Model Çıktıları

#### A. Futbol Karşılaşmaları

* **Sporting Braga - Viseu**
  * **Veri Kalitesi:** 95/100
  * **Olasılıklar:** Ev Sahibi: %47.15 | Beraberlik: %24.56 | Deplasman: %28.30
  * **Gol Beklentileri:** Over 1.5: %77.23 | Over 2.5: %53.53 | BTTS Evet: %56.05
  * **Bahis Filtresi:** `NO_POSITIVE_EXPECTED_VALUE` (Pazar: `double_chance_12`, Olasılık: %75.44, Oran: 1.06, EV: -0.2003)
  * **Simülasyon Kontrolü:** Monte Carlo: %75.4 | Stres: %75.5 | Bootstrap: %77.5 (%95 Güven Aralığı: %74.3 – %80.9)

* **Inter Milan - Lazio**
  * **Veri Kalitesi:** 95/100
  * **Olasılıklar:** Ev Sahibi: %39.24 | Beraberlik: %20.76 | Deplasman: %40.01
  * **Gol Beklentileri:** Over 1.5: %90.69 | Over 2.5: %75.90 | BTTS Evet: %74.53
  * **Bahis Filtresi:** `VALUE_CANDIDATE_REVIEW` (Pazar: `btts_yes`, Olasılık: %74.53, Oran: 1.35, EV: +0.0061)
  * **Simülasyon Kontrolü:** Monte Carlo: %74.5 | Stres: %74.2 | Bootstrap: %73.8 (%95 Güven Aralığı: %65.3 – %81.2)

* **Sporting CP - Estoril**
  * **Veri Kalitesi:** 95/100
  * **Olasılıklar:** Ev Sahibi: %66.68 | Beraberlik: %18.63 | Deplasman: %14.69
  * **Bahis Filtresi:** `BELOW_MINIMUM_CONFIDENCE` (Pazar: `over_2_5`, Olasılık: %62.73, Oran: 1.24, EV: -0.2222)

* **Machida Zelvia - Kashiwa Reysol**
  * **Veri Kalitesi:** 95/100
  * **Olasılıklar:** Ev Sahibi: %30.60 | Beraberlik: %26.85 | Deplasman: %42.55
  * **Bahis Filtresi:** `NO_POSITIVE_EXPECTED_VALUE` (Pazar: `under_3_5`, Olasılık: %76.13, Oran: 1.14, EV: -0.1321)

* **Sanfrecce Hiroshima - Gamba Osaka**
  * **Veri Kalitesi:** 95/100
  * **Olasılıklar:** Ev Sahibi: %45.66 | Beraberlik: %24.41 | Deplasman: %29.93
  * **Bahis Filtresi:** `NO_POSITIVE_EXPECTED_VALUE` (Pazar: `over_1_5`, Olasılık: %78.33, Oran: 1.06, EV: -0.1697)

#### B. Basketbol Karşılaşmaları

* **Besiktas - Fenerbahçe Tarfin**
  * **Veri Kalitesi:** 95/100
  * **Olasılıklar:** Ev Sahibi Kazanma: %38.13 | Deplasman Kazanma: %61.87
  * **Bahis Filtresi:** `BELOW_MINIMUM_CONFIDENCE` (Pazar: `away_win`, Olasılık: %61.87, Oran: 1.19, EV: -0.2638)

* **Hapoel Tel Aviv - Partizan Mozzart Bet Beograd**
  * **Veri Kalitesi:** 95/100
  * **Olasılıklar:** Ev Sahibi Kazanma: %50.62 | Deplasman Kazanma: %49.38
  * **Bahis Filtresi:** `BELOW_MINIMUM_CONFIDENCE` (Pazar: `home_win`, Olasılık: %50.62, Oran: 1.22, EV: -0.3824)

* **Bayern Munchen - Olympiacos Piraeus B.C.**
  * **Veri Kalitesi:** 95/100
  * **Olasılıklar:** Ev Sahibi Kazanma: %51.35 | Deplasman Kazanma: %48.65
  * **Bahis Filtresi:** `BELOW_MINIMUM_CONFIDENCE` (Pazar: `home_win`, Olasılık: %51.35, Oran: 2.74, EV: +0.4070)

* **Zalgiris Kaunas - Valencia**
  * **Veri Kalitesi:** 95/100
  * **Olasılıklar:** Ev Sahibi Kazanma: %54.52 | Deplasman Kazanma: %45.48
  * **Bahis Filtresi:** `BELOW_MINIMUM_CONFIDENCE` (Pazar: `home_win`, Olasılık: %54.52, Oran: 1.56, EV: -0.1495)

---

### 3. Risk ve Model Uyarıları (Sistem Notları)
* **Temel Sürüm Sınırlamaları:** Gol ve sayı oranları, takımın kendi attığı ve rakibin yediği ortalamaların eşit ağırlıklı birleşimiyle hesaplanmıştır. xG, lig ortalaması, kadro/sakatlık veya rakip gücü düzeltmeleri bu temel sürümde yer almamaktadır.
* **Poisson ve Normal Dağılım Varsayımları:** Poisson (futbol) ve normal dağılım (basketbol) modelleri belirli matematiksel sınır ve varsayımlara dayanmakta olup, uzatma, tempo ve lig bazlı dinamikler model belirsizliği barındırabilir.

---

### 4. Sonuç ve Bahis Öneri Özeti
* **Oynanabilir Bahis Adayı Kontrolü:** 
  * `BELOW_MINIMUM_CONFIDENCE`: 8
  * `NO_POSITIVE_EXPECTED_VALUE`: 5
  * `ODDS_REQUIRED`: 926
  * `SIMULATION_CONFIDENCE_BELOW_MINIMUM`: 1
* **Final Kararı:** Bu çalıştırmada güvenlik kapılarını ve pozitif EV kriterlerini tam olarak geçen bir bahis adayı bulunmamaktadır. **Sistem tarafından önerilen aktif bir bahis bulunmamaktadır.**

> *AI yorumları istatistiksel doğrulama değildir; kazanç garantisi verilmez.*

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
