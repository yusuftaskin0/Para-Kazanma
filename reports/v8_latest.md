# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-19T20:33:24.197035+00:00
- Futbol fikstürü: 40
- Basketbol fikstürü: 20
- Analize uygun maç: 15
- Kalite nedeniyle engellenen: 0
- Analiz hatası: 13
- Kaydedilen pre-match tahmin: 0
- Sonuçlandırılan tahmin: 0

## Veri kaynağı / sonuç doğrulama uyarıları
- Veri kaynağı uyarısı yok.

## Performans değerlendirmesi
- Sonuçlandırılmış tahmin sayısı: 0
- Pazar gözlemi: 0
- Brier: None
- Log-loss: None
- Eşik 0.5 sınıflandırma doğruluğu: None
- 10 tahminlik erken uyarı penceresi hazır: False

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

### Critical Review of the Quantitative Sports Report

#### 1. System Status & Operational Overview
* **Timestamp:** 2026-12-19T20:33:24.197035+00:00
* **Fixture Load:** 40 football matches, 20 basketball matches.
* **Execution Summary:** Out of the total fixtures, 15 matches successfully passed into recorded pre-match estimations, while **13 fixtures failed** due to external data source errors.
* **Expected Value (EV):** Explicitly uncalculated due to the absence of market odds ("Oran verilmediği için EV hesaplanmadı").

---

#### 2. Statistical Evidence vs. AI Opinion
* **Statistical Output:** The numerical probabilities provided (e.g., win/loss percentages, goal thresholds, and point margins) are derived strictly from algorithmic models (such as Poisson distribution approaches for football and normal distribution approaches for basketball).
* **Model Limitations & Warnings:** The report explicitly flags structural constraints in its underlying logic:
  * Goal and point rates combine team scoring averages and opponent concession averages using equal weighting.
  * Basic versions **lack** adjustments for league averages, expected goals ($xG$), roster/injury reports, tempo, or relative opponent strength.
  * Football models rely on Poisson assumptions with a 12-goal distribution limit.
  * Basketball models assume a fixed 2.5-point home-court advantage and a minimum 6-point standard deviation baseline.
* **AI Opinion:** The engine notes that external AI providers (Gemini, Openrouter) were set to `NOT_RUN`. Any broader interpretation beyond the raw probabilistic outputs remains strictly speculative and distinct from empirical verification.

---

#### 3. Data Integrity & Error Analysis
* **API Failures:** A significant cluster of fixtures across both sports resulted in `ANALİZ HATASI` due to `DataSourceError: SportScore HTTP hatası 429`. 
  * *Interpretation:* HTTP status code 429 denotes "Too Many Requests" (rate limiting) from the SportScore API endpoint (`https://sportscore.com/api/widget/team/`). This indicates that data retrieval was blocked or throttled upstream before quantitative models could process the historical inputs.
* **Performance Metrics:** Because there are 0 finalized historical predictions (`Sonuçlandırılmış tahmin sayısı: 0`), performance metrics such as Brier score, Log-loss, and classification accuracy are returned as `None`. The system lacks the maturity window required for empirical error tracking (`10 tahminlik erken uyarı penceresi hazır: False`).

---

#### 4. Risk & Compliance Notice
* No betting profit is promised, implied, or guaranteed by these quantitative outputs. 
* Probabilities reflect mathematical modeling under baseline assumptions and do not account for real-time market movements or unmodeled variables.
### Openrouter
- Durum: SUCCEEDED

**Skeptical Secondary Review — Quantitative Risk Engine V8.0 Report**

**1. Source of Truth and Scope**
The supplied Python report is treated as the source of numerical truth for this review. I do not independently verify match results, odds, or model outputs against external data. The Gemini commentary included in the prompt is explicitly labeled as non-independent evidence; it is a narrative summary of the report, not statistical validation, and I do not treat it as corroboration of any probability.

**2. Inventory and Internal Consistency**
- **Claimed fixture load:** 40 football + 20 basketball = 60 matches.
- **Visible in the supplied excerpt:** 28 matches (23 football, 5 basketball).
  - **Analysis errors:** 13 total (11 football, 2 basketball), all attributed to `SportScore HTTP hatası 429` (rate limiting).
  - **Predictions listed:** 15 total (12 football, 3 basketball), all marked `TAHMİN ZATEN KAYITLI` (“prediction already recorded”).
- **Unaccounted fixtures:** 32 of the 60 claimed fixtures do not appear in the visible text. Their status is unknown from this excerpt.
- **Summary fields vs. visible content:** The report states `Analize uygun maç: 15` and `Analiz hatası: 13`, which aligns with the visible listed items. However, it also states `Kaydedilen pre-match tahmin: 0` (“pre-match predictions recorded: 0”) despite displaying 15 matches with full probability outputs. The report does not explain whether these 15 were cached from a prior run, newly computed but not flagged as “recorded,” or otherwise. This is an unresolved inconsistency in the supplied text.

**3. Expected Value (EV)**
The report explicitly states: *“Oran verilmediği için EV hesaplanmadı”* (EV not calculated because odds were not provided).  
**Consequence:** No expected value, betting edge, or profitability can be inferred from this report. Probabilities alone are not actionable betting signals.

**4. Model Limitations (Disclosed by the Report Itself)**
The report lists structural constraints that apply to all displayed predictions:
- **Football:** Goal rates are equal-weight combinations of team scoring and opponent concession averages. No league-average, xG, roster/injury, or opponent-strength adjustments. Relies on Poisson assumptions with a 12-goal distribution cap.
- **Basketball:** Score averages are equal-weight combinations of team scoring and opponent concession. Standard deviation defaults to a “cautious 10/8-point basis” if missing. Assumes normal distribution, a fixed 2.5-point home-court advantage, and a minimum 6-point standard deviation. No tempo, overtime, roster, or league adjustments.

**Observation on basketball totals:** Several basketball predictions show extreme total probabilities (e.g., `under_210_5: 0.9999`, `over_210_5: 0.0001`). The report attributes this to its baseline assumptions. Without external game data or calibration history, I cannot determine whether these outputs reflect genuine model behavior or an artifact of the default standard deviation and fixed home-court assumption.

**5. Data Integrity and Errors**
- 13 of 60 fixtures (~21.7%) failed because the upstream SportScore API returned HTTP 429 (Too Many Requests). This is a data-pipeline failure, not a model result.
- Because data retrieval was throttled, the 15 matches with predictions may represent a non-random subset (those whose data was accessible or cached before rate limiting). This introduces potential selection bias; the report does not address it.

**6. Performance and Calibration**
- `Sonuçlandırılmış tahmin sayısı: 0` (finalized predictions: 0).
- Performance metrics are all `None`: Brier score, log-loss, and threshold-0.5 classification accuracy.
- `10 tahminlik erken uyarı penceresi hazır: False` (early-warning window of 10 predictions not ready).
- **Conclusion:** There is no historical calibration or out-of-sample performance evidence in this report. The reliability of the displayed probabilities is unknown.

**7. AI Commentary**
- Gemini and Openrouter status: `NOT_RUN`.
- The Gemini text provided is a summary of the report’s own fields. It is not independent statistical validation and does not confirm the accuracy of any match probability.

**8. Uncertainty and Limitations for the Reader**
- All probabilities are conditional on unverified baseline assumptions (equal weighting, Poisson/normal distributions, fixed home advantage, no injury or roster data).
- No market odds were supplied, so EV cannot be computed.
- No backtesting or calibration metrics exist for this model run.
- 3

> AI yorumları Python hesaplamalarının yerine geçmez; iki sağlayıcının aynı görüşte olması bağımsız doğrulama değildir.
> Misli oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
