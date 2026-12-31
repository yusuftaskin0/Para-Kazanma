# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-31T10:29:12.077347+00:00
- Futbol fikstürü: 632
- Basketbol fikstürü: 203
- Analize uygun maç: 818
- Minimum veri kalitesi eşiği: 75/100
- Minimum model olasılığı eşiği: 70%
- Oran snapshot zamanı: 2026-12-31T10:22:12.342454+00:00
- Oran verisi kaynağı: iddaa.com:sportsbookv2
- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/
- iddaa.com fiyat paritesi: DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için
- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md
- Kalite nedeniyle engellenen: 17
- Analiz hatası: 0
- Yeni kaydedilen pre-match tahmin: 97
- Zaten kayıtlı olduğu için atlanan: 721
- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.
- Rapora dahil simülasyon kanıtı toplamı (önceden kayıtlı ve güncel kanıt; yeni çalıştırılan tekrar sayısı değildir): Monte Carlo=283450000, Stres testi=141725000, Bootstrap=28345000
- Bu çalıştırmada yeni sonuçlandırılan tahmin: 11

## Oynanabilir bahis adayı kontrolü
- Güncel oranla değerlendirilen yeni/mevcut kayıt: 818
- BELOW_MINIMUM_CONFIDENCE: 12
- NO_POSITIVE_EXPECTED_VALUE: 78
- ODDS_REQUIRED: 687
- SIMULATION_CONFIDENCE_BELOW_MINIMUM: 30
- VALUE_CANDIDATE_REVIEW: 11
- Adaylar yalnızca rapor üretildiği anda 15 dakikadan yeni fiyatla listelenir; kupon öncesi iddaa.com'da fiyat ve MBS yeniden doğrulanmalıdır:
- football | hatta - shabab al ahli | away_goals_under_3_5 | MBS=2 | P=91.2% | oran=1.11 | EV/birim=0.0120 | MC=91.3% | stres=87.0% | bootstrap=90.9% | bootstrap %95 aralığı=84.5%–96.0% | kalite=95 | 2027-01-03T15:45:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00
- football | Dubai United - Al-Ain FC | away_goals_under_3_5 | MBS=2 | P=89.1% | oran=1.15 | EV/birim=0.0250 | MC=89.1% | stres=84.5% | bootstrap=88.8% | bootstrap %95 aralığı=80.6%–95.0% | kalite=95 | 2027-01-02T12:55:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00
- football | Melbourne Victory - Perth Glory | home_goals_under_2_5 | MBS=1 | P=87.4% | oran=1.23 | EV/birim=0.0753 | MC=87.5% | stres=83.2% | bootstrap=87.2% | bootstrap %95 aralığı=79.7%–93.7% | kalite=95 | 2027-01-03T06:00:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00
- football | Middlesbrough - Preston North End | home_goals_under_3_5 | MBS=1 | P=89.1% | oran=1.16 | EV/birim=0.0339 | MC=89.0% | stres=84.2% | bootstrap=88.7% | bootstrap %95 aralığı=79.1%–95.7% | kalite=95 | 2027-01-01T15:00:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00
- football | arsenal - ipswich town | home_goals_under_3_5 | MBS=1 | P=83.4% | oran=1.25 | EV/birim=0.0426 | MC=83.4% | stres=77.1% | bootstrap=83.2% | bootstrap %95 aralığı=75.3%–90.3% | kalite=95 | 2027-01-02T15:00:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00
- football | Reading - Milton Keynes Dons | away_goals_over_0_5 | MBS=2 | P=84.5% | oran=1.21 | EV/birim=0.0229 | MC=84.5% | stres=79.4% | bootstrap=84.0% | bootstrap %95 aralığı=74.5%–90.9% | kalite=95 | 2027-01-01T15:00:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00
- football | cordoba - fc andorra | away_goals_over_0_5 | MBS=1 | P=83.5% | oran=1.20 | EV/birim=0.0016 | MC=83.5% | stres=78.2% | bootstrap=83.0% | bootstrap %95 aralığı=73.4%–89.7% | kalite=80 | 2027-01-03T13:00:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00
- football | Wellington Phoenix - Newcastle Jets | double_chance_1x | MBS=1 | P=89.4% | oran=1.19 | EV/birim=0.0642 | MC=83.1% | stres=74.8% | bootstrap=82.8% | bootstrap %95 aralığı=73.0%–90.5% | kalite=95 | 2027-01-02T04:00:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00
- football | clermont - pau fc | home_goals_over_0_5 | MBS=1 | P=84.0% | oran=1.27 | EV/birim=0.0670 | MC=84.1% | stres=78.8% | bootstrap=83.3% | bootstrap %95 aralığı=72.1%–91.3% | kalite=95 | 2027-01-02T18:00:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00
- football | Villarreal CF - Sevilla FC | away_goals_over_0_5 | MBS=1 | P=85.5% | oran=1.20 | EV/birim=0.0264 | MC=85.5% | stres=80.6% | bootstrap=84.6% | bootstrap %95 aralığı=71.8%–93.1% | kalite=95 | 2027-01-03T13:00:00+00:00 | oran yakalama=2026-12-31T10:22:12.342454+00:00 | son geçerlilik=2026-12-31T10:37:12.342454+00:00

## Veri kaynağı / sonuç doğrulama uyarıları

## Gemini Google Search maç araştırması
- Araştırma durumu: COOLDOWN
- Benzersiz fikstür: 835
- 6 saatlik kaynaklı önbellekten kullanılan: 0
- Gemini aramasına gönderilen: 0
- Maç bazında kaynakla doğrulanan: 0
- Maç bazında kaynak bulunamayan: 835
- İşlenmeyen (bütçe/sağlayıcı): 835
- Gemini isteği: 0 / en fazla 100
- Google Search sorgusu (Google tarafından döndürülen): 0
- Sağlayıcı hatası: 0
- Kota / bekleme nedeni: ACCOUNT_QUOTA
- Yeniden deneme zamanı (UTC): 2026-12-31T21:23:32.677274+00:00
- Kaynaklı araştırma raporu: reports/v8_match_research_latest.html
- Araştırma JSON verisi: reports/v8_match_research_latest.json
- Araştırma içeriği bağlam amaçlıdır; Python model olasılıklarını, oranları, EV'yi, simülasyonları veya bahis kapılarını değiştirmez.
- Maliyet notu: Google Gemini 3 search grounding may bill each Search query generated by a prompt; request count is not a billing-query cap.
- Doğrudan iddaa.com fiyat eşleştirme özeti: 138/835 fikstür fiyatlandı; 490 etkinlik döndü; 138 tam kimlik eşleşmesi; 289 MBS=1 olmadığı için fiyatlamadan elendi; 26 MBS=1 dışı etkinlik kesin maç kimliğiyle bulundu ama fiyatı güvenlik gereği kullanılmadı; 97 MBS=1 etkinlikten 138 tam kimlik eşleşmesi; 96 iddaa kaynaklı ek fikstür oluşturuldu; 318 SportScore takım araması; 0 arama bütçesi nedeniyle atlanan takım sorgusu; 238 takım slug eşleşmesi bulundu; 80 takım araması slug bulamadı; 36 ev sahibi ve 44 deplasman slug'ı bulunamadı; slug bulunamayan takım örnekleri: [{'sport': 'football', 'event_id': '3505015', 'competition': 'İspanya LaLiga Haftalık Bahisler', 'side': 'home', 'source_team_name': 'LaLiga', 'query': 'LaLiga', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['LaLiga Academy HPC']}, {'sport': 'football', 'event_id': '3505015', 'competition': 'İspanya LaLiga Haftalık Bahisler', 'side': 'away', 'source_team_name': '18. Hafta (10 Maç)', 'query': '18. Hafta (10 Maç)', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'football', 'event_id': '3423143', 'competition': 'Suudi Arabistan Pro Lig', 'side': 'home', 'source_team_name': 'AL Faisaly FC', 'query': 'AL Faisaly FC', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['Al Faisaly', 'Al-Faisaly Amman', 'Al-Faisaly Harmah Youth', 'Al Faisaly Harmah U21', 'Al Faisaly Amman U20', 'Al Faisaly Amman U21', 'Al Faisaly Amman Reserves', 'Al Faisaly Amman U19']}, {'sport': 'football', 'event_id': '3432605', 'competition': 'Portekiz Kupası', 'side': 'home', 'source_team_name': 'FC Felgueiras 1932', 'query': 'FC Felgueiras 1932', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['Felgueiras 1932 (w)']}, {'sport': 'football', 'event_id': '3505014', 'competition': 'İngiltere Premier Lig Haftalık Bahisler', 'side': 'home', 'source_team_name': 'Premier Lig', 'query': 'Premier Lig', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'football', 'event_id': '3505014', 'competition': 'İngiltere Premier Lig Haftalık Bahisler', 'side': 'away', 'source_team_name': '19. Hafta (10 Maç)', 'query': '19. Hafta (10 Maç)', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'football', 'event_id': '3505016', 'competition': 'İtalya Serie A Haftalık Bahisler', 'side': 'home', 'source_team_name': 'Serie A', 'query': 'Serie A', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['Italy Serie B XI', 'Ecole De Foot Des Brasseries', 'Italy Serie D Selection U18', 'Italy Serie B U21']}, {'sport': 'football', 'event_id': '3505016', 'competition': 'İtalya Serie A Haftalık Bahisler', 'side': 'away', 'source_team_name': '17. Hafta (10 Maç)', 'query': '17. Hafta (10 Maç)', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'football', 'event_id': '3484311', 'competition': 'Fransa Ligue 2', 'side': 'away', 'source_team_name': 'AS Nancy', 'query': 'AS Nancy', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'football', 'event_id': '3492304', 'competition': 'Katar Emir Kupası', 'side': 'home', 'source_team_name': 'Kharitiyat', 'query': 'Kharitiyat', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['Al-Kharitiyath SC U23']}, {'sport': 'football', 'event_id': '3434543', 'competition': 'Birleşik Arap Emirlikleri Gulf Ligi', 'side': 'home', 'source_team_name': 'AL Khaleej Khor Fakkan', 'query': 'AL Khaleej Khor Fakkan', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': []}, {'sport': 'football', 'event_id': '3434477', 'competition': 'Birleşik Arap Emirlikleri Gulf Ligi', 'side': 'home', 'source_team_name': 'AL Dhafra Scc', 'query': 'AL Dhafra Scc', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['Al Dhafra SCC U19']}, {'sport': 'football', 'event_id': '3425733', 'competition': 'İspanya La Liga 2', 'side': 'away', 'source_team_name': 'CE Sabadell FC', 'query': 'CE Sabadell FC', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['CE Sabadell B']}, {'sport': 'football', 'event_id': '3428609', 'competition': 'Fransa Ligue 2', 'side': 'away', 'source_team_name': 'St Etienne', 'query': 'St Etienne', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['St Etienne  U19 Women', 'St Etienne U19(w)', 'Metare St-Etienne']}, {'sport': 'football', 'event_id': '3423259', 'competition': 'Fransa Ligue 2', 'side': 'away', 'source_team_name': 'US Boulogne', 'query': 'US Boulogne', 'ambiguous': False, 'response_keys': ['competitions', 'players', 'query', 'sport', 'teams'], 'candidate_names': ['US Boulogne U17', 'US Boulogne U19']}]; slug araması başarısız etkinlik örnekleri: [{'event_id': '3505015', 'sport': 'football', 'competition': 'İspanya LaLiga Haftalık Bahisler', 'mbs': 1, 'kickoff': '2027-01-02T13:00:00+00:00', 'home': 'LaLiga', 'away': '18. Hafta (10 Maç)', 'home_slug_found': False, 'away_slug_found': False}, {'event_id': '3423143', 'sport': 'football', 'competition': 'Suudi Arabistan Pro Lig', 'mbs': 2, 'kickoff': '2027-01-02T13:30:00+00:00', 'home': 'AL Faisaly FC', 'away': 'AL Riyadh', 'home_slug_found': False, 'away_slug_found': True}, {'event_id': '3432605', 'sport': 'football', 'competition': 'Portekiz Kupası', 'mbs': 2, 'kickoff': '2026-12-31T11:00:00+00:00', 'home': 'FC Felgueiras 1932', 'away': 'CF Estrela', 'home_slug_found': False, 'away_slug_found': True}, {'event_id': '3505014', 'sport': 'football', 'competition': 'İngiltere Premier Lig Haftalık Bahisler', 'mbs': 1, 'kickoff': '2027-01-01T20:00:00+00:00', 'home': 'Premier Lig', 'away': '19. Hafta (10 Maç)', 'home_slug_found': False, 'away_slug_found': False}, {'event_id': '3505016', 'sport': 'football', 'competition': 'İtalya Serie A Haftalık Bahisler', 'mbs': 1, 'kickoff': '2027-01-02T11:30:00+00:00', 'home': 'Serie A', 'away': '17. Hafta (10 Maç)', 'home_slug_found': False, 'away_slug_found': False}, {'event_id': '3484311', 'sport': 'football', 'competition': 'Fransa Ligue 2', 'mbs': 1, 'kickoff': '2027-01-04T19:45:00+00:00', 'home': 'Metz', 'away': 'AS Nancy', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3492304', 'sport': 'football', 'competition': 'Katar Emir Kupası', 'mbs': 2, 'kickoff': '2027-01-01T16:00:00+00:00', 'home': 'Kharitiyat', 'away': 'AL Waab', 'home_slug_found': False, 'away_slug_found': True}, {'event_id': '3434543', 'sport': 'football', 'competition': 'Birleşik Arap Emirlikleri Gulf Ligi', 'mbs': 2, 'kickoff': '2027-01-03T12:55:00+00:00', 'home': 'AL Khaleej Khor Fakkan', 'away': 'AL Ittihad Kalba', 'home_slug_found': False, 'away_slug_found': True}, {'event_id': '3434477', 'sport': 'football', 'competition': 'Birleşik Arap Emirlikleri Gulf Ligi', 'mbs': 2, 'kickoff': '2027-01-02T12:55:00+00:00', 'home': 'AL Dhafra Scc', 'away': 'Ajman Club', 'home_slug_found': False, 'away_slug_found': True}, {'event_id': '3425733', 'sport': 'football', 'competition': 'İspanya La Liga 2', 'mbs': 1, 'kickoff': '2027-01-02T15:15:00+00:00', 'home': 'Girona', 'away': 'CE Sabadell FC', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3428609', 'sport': 'football', 'competition': 'Fransa Ligue 2', 'mbs': 1, 'kickoff': '2027-01-04T19:45:00+00:00', 'home': 'Annecy FC', 'away': 'St Etienne', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3423259', 'sport': 'football', 'competition': 'Fransa Ligue 2', 'mbs': 1, 'kickoff': '2027-01-02T18:00:00+00:00', 'home': 'Dunkerque', 'away': 'US Boulogne', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3420644', 'sport': 'football', 'competition': 'Suudi Arabistan Pro Lig', 'mbs': 2, 'kickoff': '2027-01-01T14:00:00+00:00', 'home': 'Neom SC', 'away': 'Ahli Saudi', 'home_slug_found': True, 'away_slug_found': False}, {'event_id': '3423141', 'sport': 'football', 'competition': 'Suudi Arabistan Pro Lig', 'mbs': 2, 'kickoff': '2027-01-02T14:55:00+00:00', 'home': 'AL Draih', 'away': 'AL Shabab FC (KSA)', 'home_slug_found': False, 'away_slug_found': False}, {'event_id': '3423142', 'sport': 'football', 'competition': 'Suudi Arabistan Pro Lig', 'mbs': 2, 'kickoff': '2027-01-02T16:30:00+00:00', 'home': 'AL Qadisiyah FC', 'away': 'AL Khaleej Saihat FC', 'home_slug_found': False, 'away_slug_found': False}]; arama hataları: []; 81 gerçek takım adı uyuşmazlığı; 53 etkinlikte aynı saatte SportScore fikstürü yok; 192 etkinlikte aynı saat/lig fikstürü yok; 0 lig ve 0 başlama zamanı uyuşmazlığı; 0 belirsiz eşleşme atlandı; 193 açık takım alias'ı kullanıldı. Bookmaker Last-Modified zamanı yok; HTTP yanıt yakalama kanıtı doğrulandı. 15 dakikalık kapı yanıt yakalama zamanına uygulanır; market değişim zamanı iddia edilmez. Örnek lig uyuşmazlıkları: []; örnek takım uyuşmazlıkları: [{'event_id': '3420621', 'iddaa_home': 'Golik North District', 'iddaa_away': 'Eastern Sports Club', 'iddaa_competition': 'Hong Kong Premier Lig', 'kickoff_utc': '2027-01-01T07:00:00+00:00', 'same_time_fixture_candidate_count': 1, 'same_time_fixture_candidates': [{'home': 'North District', 'away': 'Eastern SC', 'competition': 'Chinese Hong Kong Premier League', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'North District', 'away': 'Eastern SC', 'competition': 'Chinese Hong Kong Premier League'}]}, {'event_id': '3425762', 'iddaa_home': 'Murcia', 'iddaa_away': 'Villarreal B', 'iddaa_competition': 'İspanya Primera RFEF', 'kickoff_utc': '2027-01-04T20:15:00+00:00', 'same_time_fixture_candidate_count': 3, 'same_time_fixture_candidates': [{'home': 'Estoril', 'away': 'Maritimo', 'competition': 'Portuguese Primeira Liga', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Real Murcia', 'away': 'Villarreal B', 'competition': 'Spanish Primera División RFEF', 'home_name_exact': False, 'away_name_exact': True}, {'home': 'Internacional RS U20', 'away': 'Independencia FC U20', 'competition': 'Copinha', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Real Murcia', 'away': 'Villarreal B', 'competition': 'Spanish Primera División RFEF'}]}, {'event_id': '3425693', 'iddaa_home': 'FC Arzignano Valchiampo', 'iddaa_away': 'Calcio Lecco 1912', 'iddaa_competition': 'İtalya Serie C', 'kickoff_utc': '2027-01-03T13:30:00+00:00', 'same_time_fixture_candidate_count': 7, 'same_time_fixture_candidates': [{'home': 'AC Dolomiti Bellunesi', 'away': 'US Folgore Caratese', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Atalanta U23', 'away': 'FC Vado', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Albinoleffe', 'away': 'Giana', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Arzignano Valchiampo', 'away': 'Lecco', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Gubbio', 'away': 'Guidonia', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Inter Milan U23', 'away': 'Catania FC', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Avenir Sportif Beziers U19', 'away': 'Ajaccio Gfco U19', 'competition': 'French U19 Youth League', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'AC Dolomiti Bellunesi', 'away': 'US Folgore Caratese', 'competition': 'Italian Serie C'}, {'home': 'Atalanta U23', 'away': 'FC Vado', 'competition': 'Italian Serie C'}, {'home': 'Albinoleffe', 'away': 'Giana', 'competition': 'Italian Serie C'}, {'home': 'Arzignano Valchiampo', 'away': 'Lecco', 'competition': 'Italian Serie C'}, {'home': 'Gubbio', 'away': 'Guidonia', 'competition': 'Italian Serie C'}, {'home': 'Inter Milan U23', 'away': 'Catania FC', 'competition': 'Italian Serie C'}]}, {'event_id': '3428590', 'iddaa_home': 'AS Ostia Mare Lido Calcio', 'iddaa_away': 'Perugia', 'iddaa_competition': 'İtalya Serie C', 'kickoff_utc': '2027-01-04T19:30:00+00:00', 'same_time_fixture_candidate_count': 5, 'same_time_fixture_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': True}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C'}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C'}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C'}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C'}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C'}]}, {'event_id': '3423143', 'iddaa_home': 'AL Faisaly FC', 'iddaa_away': 'AL Riyadh', 'iddaa_competition': 'Suudi Arabistan Pro Lig', 'kickoff_utc': '2027-01-02T13:30:00+00:00', 'same_time_fixture_candidate_count': 9, 'same_time_fixture_candidates': [{'home': 'Al Faisaly', 'away': 'Al Riyadh', 'competition': 'Saudi Professional League', 'home_name_exact': False, 'away_name_exact': True}, {'home': 'Novara', 'away': 'JuventusU23', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Forli', 'away': 'US Sambenedettese', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'US Pianese', 'away': 'SS Città di Campobasso', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Spezia', 'away': 'Grosseto', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Sassari Torres', 'away': 'Livorno', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'AS Sorrento Calcio', 'away': 'Salernitana', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'OCK Olympique de Khouribga', 'away': 'USM Oujda', 'competition': 'Morocco Botola 2', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Al-Madina SC', 'away': 'Asswehly SC', 'competition': 'Libyan Premier League', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Al Faisaly', 'away': 'Al Riyadh', 'competition': 'Saudi Professional League'}]}, {'event_id': '3428591', 'iddaa_home': 'Scafatese Calcio 1922', 'iddaa_away': 'FC Giugliano 1928', 'iddaa_competition': 'İtalya Serie C', 'kickoff_utc': '2027-01-04T19:30:00+00:00', 'same_time_fixture_candidate_count': 5, 'same_time_fixture_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C'}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C'}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C'}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C'}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C'}]}, {'event_id': '3425698', 'iddaa_home': 'AC Lumezzane', 'iddaa_away': 'Acd Ospitaletto', 'iddaa_competition': 'İtalya Serie C', 'kickoff_utc': '2027-01-03T11:30:00+00:00', 'same_time_fixture_candidate_count': 8, 'same_time_fixture_candidates': [{'home': 'Inter Milan', 'away': 'Sassuolo', 'competition': 'Italian Serie A', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Lumezzane', 'away': 'A.C. Ospitaletto', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Cavese', 'away': 'Bari', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Foggia', 'away': 'Crotone', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Churriana de la Vega', 'away': 'UD Torre del Mar', 'competition': 'Spanish Tercera División RFEF', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'East Bengal FC', 'away': 'Odisha FC', 'competition': 'Indian Super League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Sanya Team', 'away': 'Baisha Team', 'competition': 'Hainan Football City League', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'inter milan', 'away': 'sassuolo', 'competition': 'İtalya Serie A', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'Lumezzane', 'away': 'A.C. Ospitaletto', 'competition': 'Italian Serie C'}, {'home': 'Cavese', 'away': 'Bari', 'competition': 'Italian Serie C'}, {'home': 'Foggia', 'away': 'Crotone', 'competition': 'Italian Serie C'}]}, {'event_id': '3428593', 'iddaa_home': 'SSD Casarano Calcio', 'iddaa_away': 'Potenza Calcio', 'iddaa_competition': 'İtalya Serie C', 'kickoff_utc': '2027-01-04T19:30:00+00:00', 'same_time_fixture_candidate_count': 5, 'same_time_fixture_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C'}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C'}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C'}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C'}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C'}]}, {'event_id': '3428592', 'iddaa_home': 'Barletta Calcio', 'iddaa_away': 'Casertana FC', 'iddaa_competition': 'İtalya Serie C', 'kickoff_utc': '2027-01-04T19:30:00+00:00', 'same_time_fixture_candidate_count': 5, 'same_time_fixture_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C'}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C'}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C'}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C'}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C'}]}, {'event_id': '3428589', 'iddaa_home': 'SSD Vis Pesaro 1898', 'iddaa_away': 'Pescara Calcio', 'iddaa_competition': 'İtalya Serie C', 'kickoff_utc': '2027-01-04T19:30:00+00:00', 'same_time_fixture_candidate_count': 5, 'same_time_fixture_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C', 'home_name_exact': False, 'away_name_exact': False}], 'same_competition_candidates': [{'home': 'AS Ostia Mare', 'away': 'Perugia', 'competition': 'Italian Serie C'}, {'home': 'Barletta', 'away': 'US Casertana 1908', 'competition': 'Italian Serie C'}, {'home': 'Scafatese', 'away': 'A.S.D. Giugliano Calcio 1928', 'competition': 'Italian Serie C'}, {'home': 'Vis Pesaro', 'away': 'Pescara', 'competition': 'Italian Serie C'}, {'home': 'Casarano', 'away': 'Potenza', 'competition': 'Italian Serie C'}]}]; Ayrıntılı, yapılandırılmış eşleşme teşhisi: reports/iddaa_matching_latest.json. eşlenmeyen ligler: ['ALG U20', 'Adriatic Basketball Association League', 'Adriatic Basketball D2', 'B.League Premier', 'BFL 2', 'Bahrain Premier League', 'Bangladesh Federation Cup', 'Bangladesh Football League'].

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-19 → 2026-12-31
- Sonuç akışından kabul edilen tamamlanmış kayıt: 2
- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: 7
- Toplam kabul edilen tamamlanmış kayıt: 9
- Yinelenen aynı-olay sonuç kayıtları: 0
- Sonuçlandırma doğrulama hatası: 0
- Bu çalıştırmada sonuçlandırılan tahmin: 10
- Başlama zamanı geçmiş bekleyen tahmin: 348
- Sağlayıcıdan alınan ham kayıt: 2388
- Tamamlanmış sonuç olarak kabul edilen: 9
- Tahminle eşleşen maç: 9
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonuç akışında bulunmayan geçmiş tahmin: 309
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 338

### Geriye dönük sonuç tarama penceresi
- İstek penceresi: 2026-12-24 → 2026-12-31
- Etkin tarama penceresi: 2026-12-19 → 2026-12-31
- Pencere sınırı: 90 gün
- En eski bekleyen maç: 2026-12-19
- 90 günlük sınır dışında kalan bekleyen tahmin: 0
- Her spor için tarih sorgu bütçesi: 14
- Her turda öncelikli tutulan son gün: 7

### İkincil sonuç kaynağı: event_link_ledger
- Kaynak durumu: SUCCEEDED
- Bağlantılı bekleyen tahmin: 0
- Sonuç API isteği: 0
- Ham sonuç kaydı: 0
- Kesin olay kimliğiyle eşleşen tamamlanmış sonuç: 0
- Sonuçlandırılan tahmin: 0
- Tamamlanmamış olay: 0
- Geçersiz skor: 0
- Belirsiz olay kimliği: 0

### İkincil sonuç kaynağı: iddaa.com
- Kaynak durumu: PARTIAL_HISTORY_WINDOW
- Bağlantılı bekleyen tahmin: 5
- Sonuç API isteği: 3
- Ham sonuç kaydı: 5
- Kesin olay kimliğiyle eşleşen tamamlanmış sonuç: 1
- Sonuçlandırılan tahmin: 1
- Tamamlanmamış olay: 4
- Geçersiz skor: 0
- Belirsiz olay kimliği: 0
- Basketball tarih sorgusu: 3/3; sonraki tura bırakılan: 0

### Football
- Başlamış bekleyen tahmin: 279
- Sonuç akışının bu turdaki tarih sorgusu: 13
- Sonuç akışındaki bekleyen tarih adayı: 13
- Sonraki turda taranacak eski tarih: 0
- Spor başına tarih sorgu bütçesi: 14
- Ham sonuç kaydı: 1232
- Bekleyen tahminlerle kesin eşleşen ham aday: 1
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 1231
- Sonuç akışında kabul edilen tamamlanmış sonuç: 1
- Detay sorgusuyla eklenen tamamlanmış sonuç: 5
- Toplam kabul edilen tamamlanmış sonuç: 6
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 1
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 6
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 246
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 272
- Bu sporda yeni sonuçlandırılan tahmin: 7
- Detay araması denemesi: 35
- Çalıştırma başına ayrıntı API sorgu bütçesi: 60
- Bu tur için seçilen ayrıntı sorgu adayı: 30
- Ayrıntı sorgusu denenen farklı maç: 30
- Sonraki uzlaştırma turuna bırakılan tahmin: 247
- Detay aramasıyla doğrulanan: 5
- Tamamlanmamış/geçersiz detay yanıtı: 8
- Maç kimliği uyuşmazlığı: 17
- Detay isteği hatası: 5
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 0
- Takım geçmişi sorgu adayı: 93
- Takım geçmişi sorgusu: 45
- Sonraki uzlaştırma turuna bırakılan takım geçmişi sorgusu: 48
- Takım geçmişi sorgu hatası: 0
- Takım geçmişinde görülen maç kaydı: 849
- Takım geçmişinde tamamlanmış skor olarak ayrıştırılan kayıt: 0
- Tamamlanmış olsa da tahmin kimliğiyle uyuşmayan takım geçmişi kaydı: 0
- Takım geçmişi durum dağılımı: {'upcoming': 176, 'postponed': 40, 'finished': 633}
- Takım geçmişinden kesin kimlikle doğrulanan sonuç: 0
- Sonuç havuzuna eklenen takım geçmişi sonucu: 0
- Takım geçmişinden ham kayıt örneği: {"away": "Ponte Preta", "away_score": null, "away_slug": "ponte-preta", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Marilia Ac", "home_score": null, "home_slug": "marilia-ac", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-15T22:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/marilia-ac-vs-ponte-preta/4wyrn4hye45vq86/"}
- Takım geçmişinden ham kayıt örneği: {"away": "Taubate", "away_score": null, "away_slug": "taubate", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Ponte Preta", "home_score": null, "home_slug": "ponte-preta", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-23T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/taubate-vs-ponte-preta/8yomo4hykv6gq0j/"}
- Takım geçmişinden ham kayıt örneği: {"away": "Ponte Preta", "away_score": null, "away_slug": "ponte-preta", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Linense(BRA)", "home_score": null, "home_slug": "linensebra", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-28T22:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/ponte-preta-vs-linensebra/x7lm7phxowd2m2w/"}
- Takım geçmişinden ham kayıt örneği: {"away": "Osasco Sporting", "away_score": null, "away_slug": "osasco-sporting", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Ponte Preta", "home_score": null, "home_slug": "ponte-preta", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-31T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/ponte-preta-vs-osasco-sporting/vjxm8ghkg8d0r6o/"}
- Takım geçmişinden ham kayıt örneği: {"away": "Ponte Preta", "away_score": null, "away_slug": "ponte-preta", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Ituano  SP", "home_score": null, "home_slug": "ituano-sp", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-06T21:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/ponte-preta-vs-ituano-sp/4jwq2ghgkxw8m0v/"}
- Detay araması örneği: {"lookup_candidate": "3glrw7h4kdkyqdy", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "6f80ed7d0e2992f427dbd31009889c1b1e684f9aa18fe526ee2bf0a71df17d51", "result_event": {"away": "Aigle Royal du Moungo", "away_slug": "aigle-royal-du-moungo", "competition": "Cameroon Elite One", "competition_slug": "cameroon-elite-one", "home": "Stade Renard de Melong", "home_slug": "stade-renard-de-melong", "kickoff": "2026-12-30T14:30:00+00:00", "provider_match_id": "3glrw7h4kdkyqdy"}}
- Detay araması örneği: {"lookup_candidate": "965mkyh8lpldr1g", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "77b0be231da6e7caa378500a96e53da1976ec6f174718f5ff69a0644014bbdc8", "result_event": {"away": "FC Gazelle", "away_slug": "fc-gazelle", "competition": "Cameroon Elite One", "competition_slug": "cameroon-elite-one", "home": "APEJES Academy", "home_slug": "apejes-academy", "kickoff": "2026-12-27T12:45:00+00:00", "provider_match_id": "965mkyh8lpldr1g"}}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "n54qllh424v7qvy", "lookup_mode": "id", "match_keys": ["away", "away_ht_score", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_ht_score", "home_logo", "home_score", "home_shootout_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "round", "stats", "status", "status_text", "time"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "5b023793ba741ba2477775a8be3c6d3ac3d190f2aceb7f26cc878c0355bb0753", "provider_away": "V.Club Mokanda", "provider_competition": "Congo Premier League", "provider_home": "FC Nathalys", "provider_id": "n54qllh424v7qvy", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-27T15:00:00+00:00", "score_keys": [], "status": "postponed", "status_text": "Postponed"}
- Detay araması örneği: {"lookup_candidate": "jw2r09hk8oynrz8", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "c180b9307ba358c69a8e3a58a1dbce9d94000c46016e61adcb30ff4b40d22a46", "result_event": {"away": "Inter Movistar Futsal", "away_slug": "inter-movistar-futsal", "competition": "Spanish Futsal Division De Honor", "competition_slug": "spanish-futsal-division-de-honor", "home": "F.C.Barcelona Futsal", "home_slug": "fcbarcelona-futsal", "kickoff": "2026-12-27T17:00:00+00:00", "provider_match_id": "jw2r09hk8oynrz8"}}
- Detay araması örneği: {"lookup_candidate": "l7oqdehg75w4r51", "lookup_mode": "id", "outcome": "event_identity_mismatch", "prediction_id": "0629b8356ee678fc6a519b1fda6a1567fb8dee24637bef9646d83e9556c4f8de", "result_event": {"away": "Catgas Energia Futsal", "away_slug": "catgas-energia-futsal", "competition": "Spanish Futsal Division De Honor", "competition_slug": "spanish-futsal-division-de-honor", "home": "Cordoba Futsal", "home_slug": "cordoba-futsal", "kickoff": "2026-12-27T17:00:00+00:00", "provider_match_id": "l7oqdehg75w4r51"}}
- Bekleyen tahmin örneği: {"away": "America MG", "competition": "International Club Friendly", "home": "Democrata SL/MG", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "k82rekh29jj1rep"}
- Bekleyen tahmin örneği: {"away": "URT MG", "competition": "International Club Friendly", "home": "Gama", "kickoff": "2026-12-19T18:00:00+00:00", "provider_event": null, "provider_match_id": "4wyrn4hye552q86"}
- Bekleyen tahmin örneği: {"away": "Atletico PE", "competition": "International Club Friendly", "home": "Botafogo PB", "kickoff": "2026-12-19T18:30:00+00:00", "provider_event": null, "provider_match_id": "jw2r09h5ngg6rz8"}

### Basketball
- Başlamış bekleyen tahmin: 69
- Sonuç akışının bu turdaki tarih sorgusu: 12
- Sonuç akışındaki bekleyen tarih adayı: 12
- Sonraki turda taranacak eski tarih: 0
- Spor başına tarih sorgu bütçesi: 14
- Ham sonuç kaydı: 1156
- Bekleyen tahminlerle kesin eşleşen ham aday: 3
- Kimlik sorgusundan önce atlanan eşleşmeyen kayıt: 1153
- Sonuç akışında kabul edilen tamamlanmış sonuç: 1
- Detay sorgusuyla eklenen tamamlanmış sonuç: 2
- Toplam kabul edilen tamamlanmış sonuç: 3
- Aynı olaya ait yinelenen sonuç kaydı: 0
- Sonuçlandırma doğrulama hatası: 0
- Sağlayıcı kimliğiyle eşleşen: 3
- Kesin maç alanlarıyla eşleşen: 0
- Sağlayıcı slug alanlarıyla eşleşen: 0
- Toplam eşleşen tahmin fikstürü: 3
- Eşleşmeyen tamamlanmış sonuç: 0
- Sonucu bulunmayan geçmiş tahmin: 63
- Eşleştiği hâlde sonuçlandırılamayan tahmin: 0
- Henüz sonuçlandırılmamış geçmiş tahmin: 66
- Bu sporda yeni sonuçlandırılan tahmin: 3
- Detay araması denemesi: 36
- Çalıştırma başına ayrıntı API sorgu bütçesi: 60
- Bu tur için seçilen ayrıntı sorgu adayı: 30
- Ayrıntı sorgusu denenen farklı maç: 30
- Sonraki uzlaştırma turuna bırakılan tahmin: 31
- Detay aramasıyla doğrulanan: 2
- Tamamlanmamış/geçersiz detay yanıtı: 23
- Maç kimliği uyuşmazlığı: 11
- Detay isteği hatası: 0
- İstek kuyruğu dolduğu için detay araması durduruldu: False
- SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı: 7
- Takım geçmişi sorgu adayı: 43
- Takım geçmişi sorgusu: 43
- Sonraki uzlaştırma turuna bırakılan takım geçmişi sorgusu: 0
- Takım geçmişi sorgu hatası: 0
- Takım geçmişinde görülen maç kaydı: 944
- Takım geçmişinde tamamlanmış skor olarak ayrıştırılan kayıt: 0
- Tamamlanmış olsa da tahmin kimliğiyle uyuşmayan takım geçmişi kaydı: 0
- Takım geçmişi durum dağılımı: {'upcoming': 310, 'finished': 586, 'unknown': 46, 'cancelled': 2}
- Takım geçmişinden kesin kimlikle doğrulanan sonuç: 0
- Sonuç havuzuna eklenen takım geçmişi sonucu: 0
- Takım geçmişinden ham kayıt örneği: {"away": "Valley Suns", "away_score": null, "away_slug": "valley-suns", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Texas Legends", "home_score": null, "home_slug": "texas-legends", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/valley-suns-vs-texas-legends/"}
- Takım geçmişinden ham kayıt örneği: {"away": "Texas Legends", "away_score": null, "away_slug": "texas-legends", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Valley Suns", "home_score": null, "home_slug": "valley-suns", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-06T02:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/valley-suns-vs-texas-legends/"}
- Takım geçmişinden ham kayıt örneği: {"away": "Santa Cruz Warriors", "away_score": null, "away_slug": "santa-cruz-warriors", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Texas Legends", "home_score": null, "home_slug": "texas-legends", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/santa-cruz-warriors-vs-texas-legends/"}
- Takım geçmişinden ham kayıt örneği: {"away": "Texas Legends", "away_score": null, "away_slug": "texas-legends", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Rip City Remix", "home_score": null, "home_slug": "rip-city-remix", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-12T02:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/texas-legends-vs-rip-city-remix/"}
- Takım geçmişinden ham kayıt örneği: {"away": "Texas Legends", "away_score": null, "away_slug": "texas-legends", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Rip City Remix", "home_score": null, "home_slug": "rip-city-remix", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-14T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/texas-legends-vs-rip-city-remix/"}
- Detay araması örneği: {"lookup_candidate": "saint-louis-vs-fordham", "lookup_mode": "slug", "outcome": "verified_match", "prediction_id": "e8f2547e9de65a348185097fdbfd71ae7b12cde965882bc2cb7789b637332c92", "result_event": {"away": "Saint Louis Billikens", "away_slug": "saint-louis-billikens", "competition": "NCAA Division I Men's Basketball", "competition_slug": "ncaa-division-i-mens-basketball", "home": "Fordham Rams", "home_slug": "fordham-rams", "kickoff": "2026-12-31T00:00:00+00:00", "provider_match_id": "cbbd_378313"}}
- Detay araması örneği: {"lookup_candidate": "st-bonaventure-vs-vcu", "lookup_mode": "slug", "outcome": "verified_match", "prediction_id": "fa1139fa43847b46d85594c28fb491fd7c1d6e7bfd7e451a68bd79ab7d75e1f6", "result_event": {"away": "VCU Rams", "away_slug": "vcu-rams", "competition": "NCAA Division I Men's Basketball", "competition_slug": "ncaa-division-i-mens-basketball", "home": "St. Bonaventure Bonnies", "home_slug": "st-bonaventure-bonnies", "kickoff": "2026-12-31T01:00:00+00:00", "provider_match_id": "cbbd_378312"}}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "texas-arlington-vs-jacksonville", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "provider_event_lookup_slug", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "d1f93f6e7a0067c53fb2724684f5187f3f3a9c6c25f9ef1fa7a72cacc20f2a93", "provider_away": "Jacksonville", "provider_competition": "National Collegiate Athletic Association", "provider_home": "Texas Arlington", "provider_id": "y39mp4t02xevmoj", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-31T20:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Detay araması örneği: {"event_field_mismatches": [], "lookup_candidate": "virginia-lynchburg-vs-south-carolina-upstate", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "provider_event_lookup_slug", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "8dd9106c81fda6459ee4c16da3e87a52a3ed387ad88b1910bf422578fd85fc2f", "provider_away": "Virginia-lynchburg", "provider_competition": "National Collegiate Athletic Association", "provider_home": "South Carolina Upstate", "provider_id": "8yomovtgwex3q0j", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-28T19:00:00+00:00", "score_keys": [], "status": "unknown", "status_text": "To be determined"}
- Detay araması örneği: {"event_field_mismatches": ["kickoff"], "lookup_candidate": "florida-gulf-coast-u-vs-central-arkansas", "lookup_mode": "slug", "match_keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "id", "incidents", "lineups", "live_minute", "odds", "provider_event_lookup_slug", "stats", "status", "status_text", "time", "tracker", "url"], "outcome": "not_finished_or_invalid_detail", "prediction_id": "7f8f41b42083e4e3043f5d943cba8c8fa50abd9f14a4b15d8655e49dd29e3963", "provider_away": "Florida Gulf Coast U", "provider_competition": "National Collegiate Athletic Association", "provider_home": "Central Arkansas", "provider_id": "x7lm73t31lz7r2w", "provider_scores": {"away": null, "home": null}, "provider_time": "2026-12-31T19:00:00+00:00", "score_keys": [], "status": "upcoming", "status_text": "Not started"}
- Bekleyen tahmin örneği: {"away": "Zwolle", "competition": "BNXT", "home": "Feyenoord Basketbal Rotterdam", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "4jwq25tz24jnq0v"}
- Bekleyen tahmin örneği: {"away": "Costa Masnaga Women", "competition": "Italian Lega Basket Serie A Women", "home": "Famila Wuber Schio Women", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "23xmv1tp5opxmg8"}
- Bekleyen tahmin örneği: {"away": "Killester Dublin", "competition": "Basketball Ireland", "home": "Eanna", "kickoff": "2026-12-19T19:00:00+00:00", "provider_event": null, "provider_match_id": "pxwrx5tx4z19qyk"}

## Performans değerlendirmesi
- Toplam sonuçlandırılmış tahmin: 2724
- Pazar gözlemi: 40188
- Brier: 0.19431937322485957
- Log-loss: 0.5636843673167807
- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: 0.6980441922962078
- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.
- Ayrıntılı lig/pazar arşivi: 2506/8222 grup saklandı; 5716 grup 5 gözlem eşiğinin altında olduğu için ayrıntıdan çıkarıldı. Genel performans puanları tüm gözlemleri içerir.

### Maç sonucu tahmini güvenilirliği (maç başına tek kayıt)
- Tam ve doğrulanmış kazanan dağılımı olan maç: 2724
- Kazanan yönü doğruluğu: 57.0%
- Kazanan yönü doğruluğu %95 Wilson aralığı: 55.1%–58.8%
- Ortalama en yüksek model olasılığı: 54.6%
- Çok sınıflı Brier (sınıf başına ortalama): 0.1973803459664129
- Kazanan sonucu log-loss: 0.8419481489845086
- Not: Bu ölçüm maç başına tek sonuç yönünü sayar; pazar doğruluğu veya bahis getirisi değildir.
- Football: n=1698 | doğruluk=48.6% | %95 aralık=46.3%–51.0%
- Basketball: n=1026 | doğruluk=70.8% | %95 aralık=67.9%–73.5%
- Model güveni >= 70%: n=371 | isabet=89.2% | %95 Wilson=85.7%–92.0%
  - Football >= 70%: n=67 | isabet=86.6%
  - Basketball >= 70%: n=304 | isabet=89.8%
- Model güveni >= 80%: n=145 | isabet=98.6% | %95 Wilson=95.1%–99.6%
  - Football >= 80%: n=17 | isabet=100.0%
  - Basketball >= 80%: n=128 | isabet=98.4%
- Öğrenme kontrol noktası: RECORDED
- 10 tahminlik erken uyarı penceresi hazır: True
- Aktif doğrulanmış pazar kalibratörü: 38
- Bu kontrol noktasında doğrulanarak terfi eden kalibratör: 1
- Kalibre edilen pazarlar: basketball-form-venue-2.0|over_164_5
- Kalibrasyon şartı: en az 30 eğitim + 30 kronolojik holdout maçı ve holdout log-loss iyileşmesi en az 0.005.

### 30/50/75/100 sonuçlandırılmış maç kontrol noktaları
- 30 maç: Brier=0.2216926639141012 | log-loss=0.6367007450256256 | doğruluk=0.6462264150943396 | pazar gözlemi=424
- 50 maç: Brier=0.2406141064456498 | log-loss=0.6811462572178946 | doğruluk=0.6051136363636364 | pazar gözlemi=704
- 75 maç: Brier=0.22430747878474966 | log-loss=0.6416237650793503 | doğruluk=0.6432637571157496 | pazar gözlemi=1054
- 100 maç: Brier=0.21880214074977455 | log-loss=0.6296663757804348 | doğruluk=0.6509971509971509 | pazar gözlemi=1404

### Lig ve bahis pazarı kanıtı (gerçekleşmiş sonuçlar)
- Ölçülen lig/pazar grubu: 8222
- Kronolojik holdout'ta temel oranı geçen grup: 24
- Pozitif ROI için %95 bootstrap alt sınırı sıfırın üzerinde olan grup: 0
- Tahmin holdout şartı: 30 eğitim + 30 sonraki maç.
- Gerçek bahis ROI şartı: en az 30 sonuçlanmış, tüm kapılardan geçmiş bahis.
- Basketball lig/pazar ayrıntısı:
  - NCAA Division I Men's Basketball | away_win | model=basketball-normal-1.0 | maç n=280 | Brier=0.1631 | log-loss=0.4980 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_10_5 | model=basketball-normal-1.0 | maç n=280 | Brier=0.1754 | log-loss=0.5302 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_3_5 | model=basketball-normal-1.0 | maç n=280 | Brier=0.1805 | log-loss=0.5416 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_5_5 | model=basketball-normal-1.0 | maç n=280 | Brier=0.1833 | log-loss=0.5484 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_minus_10_5 | model=basketball-normal-1.0 | maç n=280 | Brier=0.0944 | log-loss=0.3204 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_minus_3_5 | model=basketball-normal-1.0 | maç n=280 | Brier=0.1447 | log-loss=0.4511 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_margin_over_minus_5_5 | model=basketball-normal-1.0 | maç n=280 | Brier=0.1261 | log-loss=0.4040 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | home_win | model=basketball-normal-1.0 | maç n=280 | Brier=0.1631 | log-loss=0.4980 | holdout=HOLDOUT_BEATS_TRAIN_BASELINE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | over_210_5 | model=basketball-normal-1.0 | maç n=192 | Brier=0.0000 | log-loss=0.0016 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - NCAA Division I Men's Basketball | over_220_5 | model=basketball-normal-1.0 | maç n=192 | Brier=0.0000 | log-loss=0.0003 | holdout=NO_VALIDATED_IMPROVEMENT | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
- Football lig/pazar ayrıntısı:
  - Algerian Ligue Professionnelle 2 | away_win | model=football-poisson-1.0 | maç n=32 | Brier=0.1613 | log-loss=0.4997 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Algerian Ligue Professionnelle 2 | btts_no | model=football-poisson-1.0 | maç n=32 | Brier=0.2587 | log-loss=0.7117 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Algerian Ligue Professionnelle 2 | btts_yes | model=football-poisson-1.0 | maç n=32 | Brier=0.2587 | log-loss=0.7117 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Algerian Ligue Professionnelle 2 | double_chance_12 | model=football-poisson-1.0 | maç n=32 | Brier=0.1735 | log-loss=0.5307 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Algerian Ligue Professionnelle 2 | double_chance_1x | model=football-poisson-1.0 | maç n=32 | Brier=0.1613 | log-loss=0.4997 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Algerian Ligue Professionnelle 2 | double_chance_x2 | model=football-poisson-1.0 | maç n=32 | Brier=0.2351 | log-loss=0.6587 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Algerian Ligue Professionnelle 2 | draw | model=football-poisson-1.0 | maç n=32 | Brier=0.1735 | log-loss=0.5307 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Algerian Ligue Professionnelle 2 | home_win | model=football-poisson-1.0 | maç n=32 | Brier=0.2351 | log-loss=0.6587 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Algerian Ligue Professionnelle 2 | over_1_5 | model=football-poisson-1.0 | maç n=32 | Brier=0.2239 | log-loss=0.6417 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
  - Algerian Ligue Professionnelle 2 | over_2_5 | model=football-poisson-1.0 | maç n=32 | Brier=0.2692 | log-loss=0.7361 | holdout=INSUFFICIENT_HOLDOUT_SAMPLE | sonuçlanmış nitelikli bahis=0 | ROI=— | ROI %95 aralığı=HESAPLANAMADI | bahis kanıtı=INSUFFICIENT_QUALIFIED_BETS
- Model sürümleri birbirinden ayrı ölçülür; 'HOLDOUT_BEATS_TRAIN_BASELINE' tahmin kalitesi sinyalidir, gerçek bahis kârlılığı değildir. 'POSITIVE_ROI_CONFIDENCE_INTERVAL' yalnızca doğrulanmış bahis sonuçları için raporlanır. ROI brüt 1 birim sabit bahis varsayımıdır; komisyon hariçtir.

### Yalnızca tüm güvenlik kapılarını geçen bahis önerileri
- Nitelikli öneri sayısı: 9
- Sonucu doğrulanmış nitelikli öneri: 0
- Sonuç bekleyen nitelikli öneri: 9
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
- Veri kalitesi ve 1X2 tahmini bulunan maç: 818
- Model olasılığı en az 70% olan sonuç: 116
- Model + MC + stres + bootstrap %95 alt sınır kapısını geçen sonuç: 4
- Önizleme: %70 model ve tüm simülasyon kapılarını geçen 4 sonuçtan ilk 4 tanesi gösteriliyor.
- FUTBOL | The New Saints - Holywell: **The New Saints kazanır** | model=89.9% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-27T07:00:45.937005+00:00
- FUTBOL | Madenat FC U21 - Al-Jazira U21: **Al-Jazira U21 kazanır** | model=99.6% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-29T07:16:23.784149+00:00
- BASKETBOL | Guangxi Jinhai Women - Beijing Ducks Women: **Beijing Ducks Women kazanır** | model=99.2% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI
- BASKETBOL | UGMK Ekaterinburg Women - Neftyanik-Titan Omsk Oblast Women: **UGMK Ekaterinburg Women kazanır** | model=99.0% | güven kontrolü=MODEL_VE_SIMULASYON_70_ESIGINI_GECTI | kaynak=KAYITLI_DEGISMEZ_TAHMIN | kayıt zamanı=2026-12-30T20:01:07.594287+00:00
- Tam maç listesi ve ayrıntılı olasılıklar: reports/v8_matches_latest.md
