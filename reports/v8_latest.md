# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-23T19:46:04.769936+00:00
- Futbol fikstürü: 629
- Basketbol fikstürü: 160
- Analize uygun maç: 765
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-23T19:45:11.241427+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 5
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 8
- Zaten kayıtlı olduğu için atlanan: 757
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Rapora dahil simülasyon kanıtı toplamı (önceden kayıtlı ve güncel kanıt; yeni çalıştırılan tekrar sayısı değildir): Monte Carlo=382500000, Stres testi=191250000, Bootstrap=38250000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 19

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 765
- BELOW_MINIMUM_CONFIDENCE: 11
- ODDS_REQUIRED: 754
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 16/770 fikstür fiyatlandı; 70 etkinlik döndü; 16 tam kimlik eşleşmesi; 54 MBS=1 olmadığı için atlandı; 16 MBS=1 etkinlikten 16 tam kimlik eşleşmesi; 14 iddaa kaynaklı ek fikstür oluşturuldu; 28 SportScore takım araması; 0 arama bütçesi nedeniyle atlanan takım sorgusu; 28 takım slug eşleşmesi bulundu; 0 takım araması slug bulamadı; 0 ev sahibi ve 0 deplasman slug'ı bulunamadı; slug bulunamayan takım örnekleri: []; slug araması başarısız etkinlik örnekleri: []; arama hataları: []; 0 gerçek takım adı uyuşmazlığı; 0 etkinlikte aynı saatte SportScore fikstürü yok; 0 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 27 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; Ayrıntılı, yapılandırılmış eşleşme teşhisi: reports/iddaa_matching_latest.json. eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League', 'Australia W-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-16 → 2026-12-23
- Sonuç akışından kabul edilen tamamlanmış kayıt: 13
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 6
- Toplam kabul edilen tamamlanmış kayıt: 19
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 19
- Başlama zamanı geçmiş bekleyen tahmin: 218
- Sağlayıcıdan alınan ham kayıt: 1031
- Tamamlanmış sonuç olarak kabul edilen: 19
- Tahminle eşleşen maç: 19
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 176
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 199

### Football
- Başlamış bekleyen tahmin: 103
- Ham sonuç kaydı: 500
- Bekleyen tahminlerle kesin eşleşen ham aday: 1
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 499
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
- Sonucu bulunmayan geçmiş tahmin: 102
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 102
- Bu sporda yeni sonuçlandırılan tahmin: 1
- Detay araması denemesi: 20
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 80
- Detay aramasıyla doğrulanan: 0
- Tamamlanmamış/geçersiz detay yanıtı: 14
- Maç kimliği uyuşmazlığı: 6
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 2
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "k82rekh29jj1rep", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8a15c6fa01fb85fed5b161004e886277f2b62db326dfbfc59463c521fbffe928", "provider_away": "America MG", "provider_competition": "International Club Friendly", "provider_home": "Democrata SL/MG", "provider_id": "k82rekh29jj1rep", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "4wyrn4hye552q86", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e4406a16e7918b56c8daa86ce0813bef6fc883ac3881a37999284bcd10756ac", "provider_away": "URT MG", "provider_competition": "International Club Friendly", "provider_home": "Gama", "provider_id": "4wyrn4hye552q86", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "jw2r09h5ngg6rz8", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8e26ed57a49b19bece61e5c3acfc0a36a0e45798ab1c4fe4d093d42a86c0a953", "provider_away": "Atletico PE", "provider_competition": "International Club Friendly", "provider_home": "Botafogo PB", "provider_id": "jw2r09h5ngg6rz8", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T18:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "l5ergph4jkg9r8k", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "90472c709b9e270cc9f233baa506a2576dd3c8bd830bf213bf9a8f518f47871e", "provider_away": "FC Zurich", "provider_competition": "Switzerland Super League", "provider_home": "FC Basel 1893", "provider_id": "l5ergph4jkg9r8k", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cut off"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "8yomo4hykg4xq0j", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "e999bc66d097a629d49368173480918e98e78bf92668d62024b7aad70d82c4eb", "provider_away": "Vitoria SC (W)", "provider_competition": "Portugal Campeonato Nacional Feminino", "provider_home": "Braga Women", "provider_id": "8yomo4hykg4xq0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-19T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 115
- Ham sonuç kaydı: 531
- Bekleyen tahminlerle kesin eşleşen ham aday: 24
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 507
- Sonuç akışında kabul edilen tamamlanmış sonuç: 12
- Detay sorgusuyla eklenen tamamlanmış sonuç: 6
- Toplam kabul edilen tamamlanmış sonuç: 18
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 18
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 18
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 74
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 97
- Bu sporda yeni sonuçlandırılan tahmin: 18
- Detay araması denemesi: 34
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 71
- Detay aramasıyla doğrulanan: 6
- Tamamlanmamış/geçersiz detay yanıtı: 24
- Maç kimliği uyuşmazlığı: 4
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 12
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "srsni-pisek-vs-bk-opava", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "333731d4ed17d3cd3eebccfab055480e1ad2201cc10234ce49a80730ffa29380", "provider_away": "BK Opava", "provider_competition": "Narodni Basketbalova Liga", "provider_home": "Srsni Pisek", "provider_id": "6ypq3kt7yj8zmd7", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T17:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "6ypq3kt7yj8zmd7", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "333731d4ed17d3cd3eebccfab055480e1ad2201cc10234ce49a80730ffa29380", "provider_away": "BK Opava", "provider_competition": "Narodni Basketbalova Liga", "provider_home": "Srsni Pisek", "provider_id": "6ypq3kt7yj8zmd7", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T17:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "ja-vichyclermont-vs-saint-quentin", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "671f7b55811d570aad86212598adbdcda07bded92d013b825a92f05a29616a1a", "provider_away": "Saint Quentin", "provider_competition": "Ligue Nationale de Basket Pro B", "provider_home": "J.A. Vichy‑Clermont", "provider_id": "318q6nt6eypjmo9", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cancelled"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "318q6nt6eypjmo9", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "671f7b55811d570aad86212598adbdcda07bded92d013b825a92f05a29616a1a", "provider_away": "Saint Quentin", "provider_competition": "Ligue Nationale de Basket Pro B", "provider_home": "J.A. Vichy‑Clermont", "provider_id": "318q6nt6eypjmo9", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Cancelled"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "texas-legends-vs-iowa-wolves", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "ec0802b15bd3f778e384b377f47b4015554a075286668333840982588494bb21", "provider_away": "Iowa Wolves", "provider_competition": "National Basketball Association G League", "provider_home": "Texas Legends", "provider_id": "n54ql7tplg47rvy", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-22T19:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "To be determined"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 960
- Pazar gözlemi: 14298
- Brier: 0.16972136907799942
- Log-loss: 0.49526947218716094
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.7385648342425514
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- Ayrıntılı lig/pazar arşivi: 764/3778 grup saklandı; 3014 grup 5 gözlem eşiğinin altında olduğu için ayrıntıdan çıkarıldı. Genel performans puanları tüm gözlemleri içerir.

### Maç sonucu tahmini güvenilirliği (maç başına tek kayıt)
- Tam ve doğrulanmış kazanan dağılımı olan maç: 960
- Kazanan yönü doğruluğu: 59.7%
- Kazanan yönü doğruluğu %95 Wilson aralığı: 56.6%–62.7%
- Ortalama en yüksek model olasılığı: 55.7%
- Çok sınıflı Brier (sınıf başına ortalama): 0.19493669802581087
- Kazanan sonucu log-loss: 0.7999168355097034
- Not: Bu ölçüm maç başına tek sonuç yönünü sayar; pazar doğruluğu veya bahis getirisi değildir.
- Football: n=531 | doğruluk=52.4% | %95 aralık=48.1%–56.6%
- Basketball: n=429 | doğruluk=68.8% | %95 aralık=64.2%–73.0%
- Model güveni >= 70%: n=136 | isabet=89.0% | %95 Wilson=82.6%–93.2%
  - Football >= 70%: n=26 | isabet=84.6%
  - Basketball >= 70%: n=110 | isabet=90.0%
- Model güveni >= 80%: n=53 | isabet=100.0% | %95 Wilson=93.2%–100.0%
  - Football >= 80%: n=8 | isabet=100.0%
  - Basketball >= 80%: n=45 | isabet=100.0%
- Öğrenme kontrol noktası: RECORDED
- 10 tahminlik erken uyarı penceresi hazır: True
- Aktif doğrulanmış pazar kalibratörü: 13
- Bu kontrol noktasında doğrulanarak terfi eden kalibratör: 4
- Kalibre edilen pazarlar: basketball-normal-1.0|home_margin_over_10_5, basketball-normal-1.0|home_margin_over_5_5, basketball-normal-1.0|home_margin_over_minus_3_5, basketball-normal-1.0|home_win
- Kalibrasyon şartı: en az 30 eğitim + 30 kronolojik holdout maçı ve holdout log-loss iyileşmesi en az 0.005.

### 30/50/75/100 sonuçlandırılmış maç kontrol noktaları
- 30 maç: Brier=0.2216926639141012 | log-loss=0.6367007450256256 | doğruluk=0.6462264150943396 | pazar gözlemi=424
- 50 maç: Brier=0.2406141064456498 | log-loss=0.6811462572178946 | doğruluk=0.6051136363636364 | pazar gözlemi=704
- 75 maç: Brier=0.22430747878474966 | log-loss=0.6416237650793503 | doğruluk=0.6432637571157496 | pazar gözlemi=1054
- 100 maç: Brier=0.21880214074977455 | log-loss=0.6296663757804348 | doğruluk=0.6509971509971509 | pazar gözlemi=1404

### Lig ve bahis pazarı kanıtı (gerçekleşmiş sonuçlar)
- Ölçülen lig/pazar grubu: 3778
- Kronolojik holdout'ta temel oranı geçen grup: 6
- Pozitif ROI için %95 bootstrap alt sınırı sıfırın üzerinde olan grup: 0
- Tahmin holdout şartı: 30 eğitim + 30 sonraki maç.
- Gerçek bahis ROI şartı: en az 30 sonuçlanmış, tüm kapılardan geçmiş bahis.
- Basketball lig/pazar ayrıntısı:
  - NCAA Division I Men's Basketball | away_win | model=basketball-normal-1.0 | maç n=217 | Brier=0.1711 | log-loss=0.5177 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_10_5 | model=basketball-normal-1.0 | maç n=217 | Brier=0.1763 | log-loss=0.5331 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_3_5 | model=basketball-normal-1.0 | maç n=217 | Brier=0.1881 | log-loss=0.5592 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_5_5 | model=basketball-normal-1.0 | maç n=217 | Brier=0.1939 | log-loss=0.5725 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_minus_10_5 | model=basketball-normal-1.0 | maç n=217 | Brier=0.1012 | log-loss=0.3393 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_minus_3_5 | model=basketball-normal-1.0 | maç n=217 | Brier=0.1536 | log-loss=0.4730 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_minus_5_5 | model=basketball-normal-1.0 | maç n=217 | Brier=0.1330 | log-loss=0.4218 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_win | model=basketball-normal-1.0 | maç n=217 | Brier=0.1711 | log-loss=0.5177 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | over_210_5 | model=basketball-normal-1.0 | maç n=187 | Brier=0.0000 | log-loss=0.0016 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | over_220_5 | model=basketball-normal-1.0 | maç n=187 | Brier=0.0000 | log-loss=0.0004 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
- Football lig/pazar ayrıntısı:
  - Tunisian Professional League 2 | away_win | model=football-poisson-1.0 | maç n=14 | Brier=0.1611 | log-loss=0.5040 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | btts_no | model=football-poisson-1.0 | maç n=14 | Brier=0.2531 | log-loss=0.6997 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | btts_yes | model=football-poisson-1.0 | maç n=14 | Brier=0.2531 | log-loss=0.6997 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | double_chance_12 | model=football-poisson-1.0 | maç n=14 | Brier=0.3263 | log-loss=0.8607 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | double_chance_1x | model=football-poisson-1.0 | maç n=14 | Brier=0.1611 | log-loss=0.5040 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | double_chance_x2 | model=football-poisson-1.0 | maç n=14 | Brier=0.1717 | log-loss=0.5289 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | draw | model=football-poisson-1.0 | maç n=14 | Brier=0.3263 | log-loss=0.8607 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | home_win | model=football-poisson-1.0 | maç n=14 | Brier=0.1717 | log-loss=0.5289 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | over_1_5 | model=football-poisson-1.0 | maç n=14 | Brier=0.2171 | log-loss=0.6252 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Tunisian Professional League 2 | over_2_5 | model=football-poisson-1.0 | maç n=14 | Brier=0.2122 | log-loss=0.6146 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
- Model sürümleri birbirinden ayrı ölçülür; 'HOLDOUT_BEATS_TRAIN_BASELINE' tahmin kalitesi sinyalidir, gerçek bahis kârlılığı değildir. 'POSITIVE_ROI_CONFIDENCE_INTERVAL' yalnızca doğrulanmış bahis sonuçları için raporlanır. ROI brüt 1 birim sabit bahis varsayımıdır; komisyon hariçtir.

### Yalnızca tüm güvenlik kapılarını geçen bahis önerileri
- Nitelikli öneri sayısı: 0
- Sonucu doğrulanmış nitelikli öneri: 0
- Sonuç bekleyen nitelikli öneri: 0
- Kazanma oranı: HESAPLANAMADI
- Kazanç/kayıp: 0/0
- 1 birim sabit bahis varsayımıyla net birim: HESAPLANAMADI
- ROI: HESAPLANAMADI
- Ölçüm kuralı: Only persisted picks passing MBS=1, exact iddaa.com quote/parity, freshness <=15 minutes, data quality >=75, model/MC/stress/bootstrap probability >=70%, and bootstrap 95% lower bound >=70%. One unit flat stake; excludes commission.
- Not: Gerçek bahis kazanma oranı yalnızca kaydedilmiş, tüm kapıları geçmiş öneriler sonuçlandığında hesaplanır. Genel pazar doğruluğu bu oranın yerine geçmez.

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: FAILED
- Hata kodu: HTTP_429

> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.
> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.

## MAÇ SONUCU TAHMİNLERİ (1X2 — bahis önerisi değildir)
- Veri kalitesi ve 1X2 tahmini bulunan maç: 765
- Model olasılığı en az 70% olan sonuç: 68
- Model + MC + stres + bootstrap %95 alt sınır kapısını geçen sonuç: 6
- Önizleme: %70 model ve tüm simülasyon kapılarını geçen 6 sonuçtan ilk 6 tanesi gösteriliyor.
- FUTBOL | Waterhouse FC - Humble Lions: **Waterhouse FC kazanır** | model=86.0% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T16:42:44.708747+00:00
- FUTBOL | Hualien Women - Kaohsiung Attackers Women: **Kaohsiung Attackers Women kazanır** | model=85.8% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-19T17:58:50.979099+00:00
- BASKETBOL | Ole Miss Rebels - Jackson State Tigers: **Ole Miss Rebels kazanır** | model=96.2% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T18:51:29.069956+00:00
- BASKETBOL | Texas Tech Red Raiders - Mississippi Valley State Delta Devils: **Texas Tech Red Raiders kazanır** | model=91.6% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T18:51:33.003613+00:00
- BASKETBOL | Baylor Bears - Mississippi Valley State Delta Devils: **Baylor Bears kazanır** | model=92.9% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T18:52:23.007583+00:00
- BASKETBOL | Texas A&M Aggies - Prairie View A&M Panthers: **Texas A&M Aggies kazanır** | model=94.4% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T18:52:51.008439+00:00
- Tam maç listesi ve ayrıntılı olasılıklar: reports/v8_matches_latest.md
