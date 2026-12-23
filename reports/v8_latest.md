# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-23T20:24:05.296876+00:00
- Futbol fikstürü: 634
- Basketbol fikstürü: 153
- Analize uygun maç: 761
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-23T20:23:07.778049+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 8
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 8
- Zaten kayıtlı olduğu için atlanan: 753
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Rapora dahil simülasyon kanıtı toplamı (önceden kayıtlı ve güncel kanıt; yeni çalıştırılan tekrar sayısı değildir): Monte Carlo=380500000, Stres testi=190250000, Bootstrap=38050000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 15

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 761
- BELOW_MINIMUM_CONFIDENCE: 10
- ODDS_REQUIRED: 748
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 3
- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.

## Veri kaynağı / sonuç doğrulama uyarıları
- Doğrudan iddaa.com fiyat eşleştirme özeti: 15/769 fikstür fiyatlandı; 63 etkinlik döndü; 15 tam kimlik eşleşmesi; 48 MBS=1 olmadığı için atlandı; 15 MBS=1 etkinlikten 15 tam kimlik eşleşmesi; 12 iddaa kaynaklı ek fikstür oluşturuldu; 24 SportScore takım araması; 0 arama bütçesi nedeniyle atlanan takım sorgusu; 24 takım slug eşleşmesi bulundu; 0 takım araması slug bulamadı; 0 ev sahibi ve 0 deplasman slug'ı bulunamadı; slug bulunamayan takım örnekleri: []; slug araması başarısız etkinlik örnekleri: []; arama hataları: []; 0 gerçek takım adı uyuşmazlığı; 0 etkinlikte aynı saatte SportScore fikstürü yok; 0 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 25 açık takım alias'ı kullanıldı. Market bazlı güncelleme zamanı akışta yok; 15 dakikalık sınır yakalama zamanına uygulanır. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: []; Ayrıntılı, yapılandırılmış eşleşme teşhisi: reports/iddaa_matching_latest.json. eşlenmeyen ligler: ['2.Basketball Bundesliga ProA', 'AFC Champions League Elite', 'Albanian Division 1', 'Albanian Super league', 'Algerian Ligue Professionnelle 1', 'Algerian Ligue Professionnelle 2', 'Australia A-League', 'Australia W-League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-16 → 2026-12-23
- Sonuç akışından kabul edilen tamamlanmış kayıt: 7
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 2
- Toplam kabul edilen tamamlanmış kayıt: 9
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 9
- Başlama zamanı geçmiş bekleyen tahmin: 211
- Sağlayıcıdan alınan ham kayıt: 1022
- Tamamlanmış sonuç olarak kabul edilen: 9
- Tahminle eşleşen maç: 9
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 176
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 202

### İkincil sonuç kaynağı: iddaa.com
- Kaynak durumu: SUCCEEDED
- Bağlantılı bekleyen tahmin: 16
- Sonuç API isteği: 2
- Ham sonuç kaydı: 11
- Kesin olay kimliğiyle eşleşen tamamlanmış sonuç: 6
- Sonuçlandırılan tahmin: 6
- Tamamlanmamış olay: 5
- Geçersiz skor: 0
- Belirsiz olay kimliği: 0

### Football
- Başlamış bekleyen tahmin: 108
- Ham sonuç kaydı: 512
- Bekleyen tahminlerle kesin eşleşen ham aday: 8
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 504
- Sonuç akışında kabul edilen tamamlanmış sonuç: 4
- Detay sorgusuyla eklenen tamamlanmış sonuç: 1
- Toplam kabul edilen tamamlanmış sonuç: 5
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 5
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 5
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 103
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 103
- Bu sporda yeni sonuçlandırılan tahmin: 5
- Detay araması denemesi: 33
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 82
- Detay aramasıyla doğrulanan: 1
- Tamamlanmamış/geçersiz detay yanıtı: 12
- Maç kimliği uyuşmazlığı: 7
- Detay isteği hatası: 13
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 2
- Detay araması örneği: {"lookup_candidate": "6ypq3nhk5gz7md7", "lookup_mode": "id", "outcome": "verified_match", "prediction_id": "8dbea04a912cda5749b5a695bc4397bc36657eae0b2339c23e999041c6799f92", "result_event": {"away": "AEL Larisa", "away_slug": "ael-larisa", "competition": "Greek Cup", "competition_slug": "greek-cup", "home": "PAOK Saloniki", "home_slug": "paok-saloniki", "kickoff": "2026-12-23T17:00:00+00:00", "provider_match_id": "6ypq3nhk5gz7md7"}}
- Detay araması örneği: {"lookup_candidate": "23xmvkhyol27qg8", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "6305d25f835da6c25b5ebe10db95a3de8cc21c6f4ad1c81039c7aaca52f789b0", "result_event": {"away": "Um Alhassam", "away_slug": "um-alhassam", "competition": "Bahrain Division 2", "competition_slug": "bahrain-division-2", "home": "Busaiteen", "home_slug": "busaiteen", "kickoff": "2026-12-23T16:30:00+00:00", "provider_match_id": "23xmvkhyol27qg8"}}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "zp5rzgh37ddyq82", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "84b3628a58fb6b53f71ec198b8ee396bc65239952e8ea1626e08e7546207538a", "provider_away": "Al-Hala", "provider_competition": "Bahrain Division 2", "provider_home": "Etehad Alreef", "provider_id": "zp5rzgh37ddyq82", "provider_time": "2026-12-23T16:00:00+00:00", "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "1l4rjnhn1dd6m7v", "lookup_mode": "id", "outcome": "rescheduled_nonfinished_event", "prediction_id": "a127ae1d95d3cbcea141948ce3a403657b67d9e6fb37167c999c508ab23d40ea", "provider_away": "Al-Shabbab", "provider_competition": "Bahrain Division 2", "provider_home": "Al-Tadhmon", "provider_id": "1l4rjnhn1dd6m7v", "provider_time": "2026-12-23T16:00:00+00:00", "status": "upcoming", "status_text": "Postponed"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "y0or5jh8pogeqwz", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "1780f74f48af13beb6f1fa661068d8e7f372598ad40e10403f20e81a66e43d27", "provider_away": "Chippa United", "provider_competition": "South Africa Premier Soccer League", "provider_home": "Durban City FC", "provider_id": "y0or5jh8pogeqwz", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-23T17:30:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Delayed"}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 103
- Ham sonuç kaydı: 510
- Bekleyen tahminlerle kesin eşleşen ham aday: 6
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 504
- Sonuç akışında kabul edilen tamamlanmış sonuç: 3
- Detay sorgusuyla eklenen tamamlanmış sonuç: 1
- Toplam kabul edilen tamamlanmış sonuç: 4
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 4
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 4
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 73
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 99
- Bu sporda yeni sonuçlandırılan tahmin: 4
- Detay araması denemesi: 39
- Çalıştırma başına ayrıntı API sorgu bütçesi: 40
- Bu tur için seçilen ayrıntı sorgu adayı: 20
- Ayrıntı sorgusu denenen farklı maç: 20
- Sonraki uzlaştırma turuna bırakılan tahmin: 66
- Detay aramasıyla doğrulanan: 1
- Tamamlanmamış/geçersiz detay yanıtı: 38
- Maç kimliği uyuşmazlığı: 0
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 14
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "cholet-vs-hapoel-holon", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "box_score", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url", "venue"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "012617e7c77198bbdaa93489987ad4ea3e307e19330a2911dfca0543c9270205", "provider_away": "Hapoel Holon", "provider_competition": "Basketball Champions League", "provider_home": "Cholet", "provider_id": "965mk8t26l3gm1g", "provider_scores": {"away": "54", "home": "45"}, "provider_time": "2026-12-23T19:00:00+00:00", "score_keys": [], "status": "live", "status_text": "3rd quarter"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "965mk8t26l3gm1g", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "box_score", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url", "venue"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "012617e7c77198bbdaa93489987ad4ea3e307e19330a2911dfca0543c9270205", "provider_away": "Hapoel Holon", "provider_competition": "Basketball Champions League", "provider_home": "Cholet", "provider_id": "965mk8t26l3gm1g", "provider_scores": {"away": "57", "home": "45"}, "provider_time": "2026-12-23T19:00:00+00:00", "score_keys": [], "status": "live", "status_text": "4th quarter"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "dijon-vs-chorale-roanne", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "36f7518c9b8260d17babbd1390cb7f60078445eefde1981cf8017c9aaecfc3cc", "provider_away": "Chorale Roanne", "provider_competition": "Ligue Nationale de Basket Pro A", "provider_home": "Dijon", "provider_id": "1l4rjztjwzxpm7v", "provider_scores": {"away": "28", "home": "54"}, "provider_time": "2026-12-23T19:30:00+00:00", "score_keys": [], "status": "live", "status_text": "Half time"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "1l4rjztjwzxpm7v", "lookup_mode": "id", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "periods", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "36f7518c9b8260d17babbd1390cb7f60078445eefde1981cf8017c9aaecfc3cc", "provider_away": "Chorale Roanne", "provider_competition": "Ligue Nationale de Basket Pro A", "provider_home": "Dijon", "provider_id": "1l4rjztjwzxpm7v", "provider_scores": {"away": "28", "home": "54"}, "provider_time": "2026-12-23T19:30:00+00:00", "score_keys": [], "status": "live", "status_text": "Half time"}
- Detay araması örneği: {"lookup_candidate": "aek-larnaca-vs-iraklis-bc", "lookup_mode": "slug", "outcome": "verified_match", "prediction_id": "91d956e03097a56f705f834324ca5b247bc618c9d20f534e092edaef8aa20185", "result_event": {"away": "Iraklis B.C.", "away_slug": "iraklis-bc", "competition": "FIBA Europe Cup", "competition_slug": "fiba-europe-cup", "home": "AEK Larnaca", "home_slug": "aek-larnaca", "kickoff": "2026-12-23T17:00:00+00:00", "provider_match_id": "l5ergytl929gr8k"}}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 975
- Pazar gözlemi: 14524
- Brier: 0.17023397085127748
- Log-loss: 0.4967541032792173
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.738019829248141
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- Ayrıntılı lig/pazar arşivi: 764/3850 grup saklandı; 3086 grup 5 gözlem eşiğinin altında olduğu için ayrıntıdan çıkarıldı. Genel performans puanları tüm gözlemleri içerir.

### Maç sonucu tahmini güvenilirliği (maç başına tek kayıt)
- Tam ve doğrulanmış kazanan dağılımı olan maç: 975
- Kazanan yönü doğruluğu: 59.8%
- Kazanan yönü doğruluğu %95 Wilson aralığı: 56.7%–62.8%
- Ortalama en yüksek model olasılığı: 55.6%
- Çok sınıflı Brier (sınıf başına ortalama): 0.1951061668182838
- Kazanan sonucu log-loss: 0.7998830009791541
- Not: Bu ölçüm maç başına tek sonuç yönünü sayar; pazar doğruluğu veya bahis getirisi değildir.
- Football: n=538 | doğruluk=52.2% | %95 aralık=48.0%–56.4%
- Basketball: n=437 | doğruluk=69.1% | %95 aralık=64.6%–73.3%
- Model güveni >= 70%: n=137 | isabet=89.1% | %95 Wilson=82.7%–93.3%
  - Football >= 70%: n=26 | isabet=84.6%
  - Basketball >= 70%: n=111 | isabet=90.1%
- Model güveni >= 80%: n=54 | isabet=100.0% | %95 Wilson=93.4%–100.0%
  - Football >= 80%: n=8 | isabet=100.0%
  - Basketball >= 80%: n=46 | isabet=100.0%
- Öğrenme kontrol noktası: RECORDED
- 10 tahminlik erken uyarı penceresi hazır: True
- Aktif doğrulanmış pazar kalibratörü: 14
- Bu kontrol noktasında doğrulanarak terfi eden kalibratör: 2
- Kalibre edilen pazarlar: football-poisson-1.0|btts_yes, football-poisson-1.0|over_2_5
- Kalibrasyon şartı: en az 30 eğitim + 30 kronolojik holdout maçı ve holdout log-loss iyileşmesi en az 0.005.

### 30/50/75/100 sonuçlandırılmış maç kontrol noktaları
- 30 maç: Brier=0.2216926639141012 | log-loss=0.6367007450256256 | doğruluk=0.6462264150943396 | pazar gözlemi=424
- 50 maç: Brier=0.2406141064456498 | log-loss=0.6811462572178946 | doğruluk=0.6051136363636364 | pazar gözlemi=704
- 75 maç: Brier=0.22430747878474966 | log-loss=0.6416237650793503 | doğruluk=0.6432637571157496 | pazar gözlemi=1054
- 100 maç: Brier=0.21880214074977455 | log-loss=0.6296663757804348 | doğruluk=0.6509971509971509 | pazar gözlemi=1404

### Lig ve bahis pazarı kanıtı (gerçekleşmiş sonuçlar)
- Ölçülen lig/pazar grubu: 3850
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
- Veri kalitesi ve 1X2 tahmini bulunan maç: 761
- Model olasılığı en az 70% olan sonuç: 71
- Model + MC + stres + bootstrap %95 alt sınır kapısını geçen sonuç: 6
- Önizleme: %70 model ve tüm simülasyon kapılarını geçen 6 sonuçtan ilk 6 tanesi gösteriliyor.
- FUTBOL | Waterhouse FC - Humble Lions: **Waterhouse FC kazanır** | model=86.0% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T16:42:44.708747+00:00
- FUTBOL | Hualien Women - Kaohsiung Attackers Women: **Kaohsiung Attackers Women kazanır** | model=85.8% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-19T17:58:50.979099+00:00
- BASKETBOL | Ole Miss Rebels - Jackson State Tigers: **Ole Miss Rebels kazanır** | model=96.2% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T18:51:29.069956+00:00
- BASKETBOL | Texas Tech Red Raiders - Mississippi Valley State Delta Devils: **Texas Tech Red Raiders kazanır** | model=91.6% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T18:51:33.003613+00:00
- BASKETBOL | Baylor Bears - Mississippi Valley State Delta Devils: **Baylor Bears kazanır** | model=92.9% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T18:52:23.007583+00:00
- BASKETBOL | Texas A&M Aggies - Prairie View A&M Panthers: **Texas A&M Aggies kazanır** | model=94.4% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-23T18:52:51.008439+00:00
- Tam maç listesi ve ayrıntılı olasılıklar: reports/v8_matches_latest.md
