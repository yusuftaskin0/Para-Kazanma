# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-20T01:44:18.277685+00:00
- Futbol fikstürü: 731
- Basketbol fikstürü: 234
- Analize uygun maç: 942
- Kalite nedeniyle engellenen: 3
- Analiz hatası: 11
- Yeni kaydedilen pre-match tahmin: 152
- Zaten kayıtlı olduğu için atlanan: 790
- Simülasyon toplamları: Monte Carlo=471000000, Stres testi=235500000, Bootstrap=47100000
- Sonuçlandırılan tahmin: 2

## Veri kaynağı / sonuç doğrulama uyarıları
- Veri kaynağı uyarısı yok.

## Sonuçlandırma kapsamı
- Sonuç penceresi: 2026-12-13 → 2026-12-20
- Başlama zamanı geçmiş bekleyen tahmin: 163
- Sağlayıcıdan alınan ham kayıt: 1404
- Tamamlanmış sonuç olarak kabul edilen: 1342
- Tahminle eşleşen maç: 2
- Eşleşmeyen tamamlanmış sonuç: 1336
- Sonuç akışında bulunmayan geçmiş tahmin: 161
- football: {'pending_past_kickoff_predictions': 77, 'provider_raw_records': 700, 'accepted_finished_results': 700, 'identity_matched_prediction_fixtures': 0, 'strict_event_fallback_fixtures': 0, 'matched_prediction_fixtures': 0, 'unmatched_finished_results': 696, 'past_predictions_without_result': 77}
- basketball: {'pending_past_kickoff_predictions': 86, 'provider_raw_records': 704, 'accepted_finished_results': 642, 'identity_matched_prediction_fixtures': 2, 'strict_event_fallback_fixtures': 0, 'matched_prediction_fixtures': 2, 'unmatched_finished_results': 640, 'past_predictions_without_result': 84}

## Performans değerlendirmesi
- Sonuçlandırılmış tahmin sayısı: 2
- Pazar gözlemi: 32
- Brier: 0.2003193731427402
- Log-loss: 0.547847693870692
- Eşik 0.5 sınıflandırma doğruluğu: 0.625
- 10 tahminlik erken uyarı penceresi hazır: False

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

### Quantitative Sports Report Review

#### 1. Executive Summary & Engine Health
* **Timestamp & Version:** Generated on `2026-12-20T01:44:18.277685+00:00` via **Quantitative Risk Engine V8.0 / V8.0.0**.
* **Fixtures & Throughput:** The engine processed **731 football** and **234 basketball** fixtures (Total: 965 raw listed). Out of these, 942 matches were deemed suitable for analysis.
* **Exceptions/Errors:** 
  * 3 matches were blocked due to low data quality (<80/100).
  * 11 analysis errors occurred (e.g., `DataValidationError: home_history için en az 3 geçerli geçmiş maç gerekli`).
* **Execution Status:** 152 new pre-match predictions were registered, while 790 were skipped because they were already recorded.

#### 2. Model Methodology & Constraints (Strict Compliance Check)
Based on the multiple built-in model warnings present across the report, the quantitative outputs are generated under strict foundational assumptions:
* **Goal/Score Probabilities:** Computed using an equal-weight combination of a team's goals scored and the opponent's goals conceded averages.
* **Omissions:** League averages, Expected Goals (xG), squad/injury updates, and opponent strength adjustments are **explicitly excluded** from this basic version.
* **Mathematical Assumptions:** Relies on Poisson distribution models with a 12-goal distribution limit, adding inherent model uncertainty. Normal distribution approaches are used for basketball alongside a flat 2.5-point home-court advantage and a minimum 6-point standard deviation base.
* **Financial Data:** As explicitly stated in the report header and footer (*"Oran verilmediği için EV hesaplanmadı"*), **no betting odds were provided**, meaning Expected Value (EV) calculations and betting profitability could not and were not computed.

#### 3. Verification & Performance Scope
* **Result Resolution Window:** 2026-12-13 to 2026-12-20.
* **Evaluated Predictions:** Out of 1,404 raw provider records and 1,342 accepted finished results, only **2 predictions** were successfully matched and finalized in the database (0 in football, 2 in basketball). 
* **Statistical Metrics (from 2 resolved predictions / 32 market observations):**
  * **Brier Score:** `0.2003`
  * **Log-loss:** `0.5478`
  * **Classification Accuracy (at 0.5 threshold):** `62.5%`
  * **Early Warning Window:** Not ready (`False`, as it requires a 10-prediction minimum threshold).

#### 4. AI Opinion vs. Statistical Evidence Notice
* The quantitative numbers (e.g., `home_win`, `btts_yes`, `over_2_5`, margins, and totals) are strictly raw outputs derived from the engine's internal mathematical formulas.
* Both external AI evaluators (**Gemini** and **Openrouter**) returned a status of `NOT_RUN`. 
* As a critical reviewer, I must emphasize that **statistical probabilities do not guarantee real-world match outcomes**, and no betting profit or financial return can be promised or inferred from these metrics.
### Openrouter
- Durum: SUCCEEDED

**Skeptical Secondary Reviewer Assessment**

**1. Report Source & Engine Status**  
The supplied Python report originates from *Quantitative Risk Engine V8.0* (timestamp: `2026-12-20T01:44:18.277685+00:00`). It is accepted here as the source of numerical output, but all values are explicitly conditional on the engine’s internal assumptions and data-filtering rules.

**2. Explicit Report Disclaimers (Must Be Preserved)**  
- **No Expected Value (EV):** `"Oran verilmediği için EV hesaplanmadı."` – Betting odds were not supplied, so EV or profitability cannot be computed.  
- **AI Not Independent Validation:** The report states verbatim: `"AI yorumları Python hesaplamalarının yerine geçmez; iki sağlayıcının aynı görüşte olması bağımsız doğrulama değildir."` Both external AI evaluators (Gemini, Openrouter) returned `NOT_RUN`. No claim of independent statistical validation may be based on AI agreement.  
- **Model Assumptions per Match:** Every fixture lists built-in warnings, e.g.:  
  - Goal probabilities are an *"eşit ağırlıklı birleşim"* (equal-weight blend) of a team’s goals scored and the opponent’s goals conceded averages.  
  - *"Lig ortalaması, xG, kadro/sakatlık ve rakip gücü düzeltmeleri bu temel sürümde yer almaz."* – League averages, Expected Goals, squad/satellite status, and opponent-strength adjustments are **explicitly excluded** from this basic version.  
  - Poisson distribution with a 12-goal distribution limit introduces *"model belirsizliği"* (model uncertainty).  
  - Basketball uses normal-distribution approaches with a fixed 2.5-point home-court advantage and a minimum 6-point standard-deviation base; adjustments for tempo, injuries, and league context are likewise excluded.  

**3. Engine Throughput & Resolution Statistics**  
- **Listed fixtures:** 965 total (731 football, 234 basketball).  
- **Suitable for analysis:** 942.  
- **Blocked:** 3 for low data quality (<80/100).  
- **Analysis errors:** 11 (e.g., `DataValidationError: home_history için en az 3 geçerli geçmiş maç gerekli`).  
- **Registered predictions:** 152 new pre-match entries; 790 skipped as already recorded.  
- **Finalized predictions (matched to results):** **2** (0 football, 2 basketball).  
- **Completed results without matching prediction:** 1,336.  
- **Simulation volume:** Monte Carlo = 471,000,000; Stress test = 235,500,000; Bootstrap = 47,100,000.  
- **Performance on the 2 resolved predictions:**  
  - Brier score: `0.2003`  
  - Log-loss: `0.5478`  
  - 0.5-threshold classification accuracy: `62.5%`  
  - Early-warning window: **Not ready** (requires a minimum of 10 predictions).  

**4. Uncertainty & Limitations (As Required)**  
- **Probabilities are model-conditioned, not certainties.** All `home_win`, `draw`, `away_win`, `over_2_5`, `btts_yes`, etc., are derived from the engine’s specified formulas under explicit exclusions. Real-match outcomes depend on factors the model deliberately omits.  
- **No betting calculus.** Without odds, no EV, return-on-investment, or edge can be extracted or implied.  
- **Structural exclusions.** The model does not incorporate xG, league-average baselines, current squad/satellite lists, injury reports, or opponent-strength corrections. Outputs should not be interpreted as reflecting actual team form or strength.  
- **Low finalization rate.** Only 2 of 942 analyzed predictions resolved to a completed result; statistical metrics (Brier, Log-loss, accuracy) are based on this minimal subset and lack broader robustness.  
- **Simulation scope.** Monte Carlo, stress-test, and bootstrap volumes are internal computational metrics; they do not guarantee predictive validity or real-world accuracy.  
- **AI commentary.** Per report rule, even if both AI evaluators had agreed, that would not constitute independent statistical validation. Both returned `NOT_RUN` herein.  

**5. Reviewer Conclusion**  
The Python report provides a structured set of quantitative outputs generated under strict, documented assumptions. As a skeptical secondary reviewer, I do not alter any calculated values, invent new facts, or claim that AI consensus provides independent validation. I state the uncertainty and limitations extracted directly from the report and its operational constraints: the numbers are analytical derivatives of the engine’s internal model, not verified forecasts or financial advice; EV cannot be calculated; and the low resolution count (2/942) severely limits any claim of robust predictive performance. All users should treat these outputs as conditional analytical results under the engine’s defined parameter space, not as guaranteed match outcomes or betting edges.

> AI yorumları Python hesaplamalarının yerine geçmez; iki sağlayıcının aynı görüşte olması bağımsız doğrulama değildir.
> Misli oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
