# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-19T19:19:26.005123+00:00
- Futbol fikstürü: 43
- Basketbol fikstürü: 20
- Analize uygun maç: 31
- Kalite nedeniyle engellenen: 0
- Analiz hatası: 3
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

# Quantitative Sports Report: Critical Review

This review evaluates the quantitative sports report provided above against its underlying data, methodological constraints, and reported errors. 

---

## 1. Statistical Evidence vs. AI Opinion
* **Statistical Evidence:** All numeric outputs—such as outcome probabilities (`home_win`, `draw`, `away_win`), double chance markets, Both Teams To Score (`btts_yes`/`btts_no`), and goal line thresholds (`under`/`over` for 1.5, 2.5, and 3.5 goals)—are derived directly from the model's internal calculations. Data quality scores (ranging from 84/100 to 95/100) are also quantitative metadata parameters.
* **AI Opinion:** The report notes that AI integrations (`Gemini` and `Openrouter`) were set to `NOT_RUN`. Consequently, no qualitative AI interpretations or subjective adjustments are present in the metrics; the report relies purely on algorithmic outputs.

## 2. Methodology & Model Constraints (Risk Engine V8.0)
The report explicitly highlights several structural limitations inherent to its baseline model. These limitations must be accounted for when interpreting the quantitative outputs:
* **Goal Rate Derivation:** Goal probabilities rely solely on an equal-weighted combination of a team's scored goals and the opponent's conceded goals.
* **Omitted Adjustments:** The baseline version lacks corrections for league averages, expected goals (`xG`), squad rotations/injuries, and relative opponent strength differentials.
* **Distributional Assumptions:** The model applies a Poisson assumption alongside a 12-goal distribution ceiling, which introduces inherent model uncertainty.
* **Expected Value (EV):** Because no betting odds were provided in the input, expected value and potential betting profitability could not and were not calculated.

## 3. Data Integrity & Execution Failures
* **DataSourceError Incidents:** 
  * In the **Futbol** section, the match *FC Basel 1893 - FC Zurich* returned an `ANALİZ HATASI` due to a `SportScoreError` during the team history request.
  * In the **Basketbol** section, both fixtures (*Stella Artois Leuven Bears - Belgacom Liege Basket* and *Kangoeroes Mechelen - Spirou Charleroi*) failed with the same data source error.
* **Match Statuses:** Out of the listed fixtures, 3 encountered fetch/analysis errors, while the remaining successfully processed matches were categorized under pre-existing prediction logs (`TAHMİN ZATEN KAYITLI`).
* **Performance Tracking:** With 0 finalized predictions currently logged, empirical performance metrics (such as Brier score, log-loss, and classification accuracy) are marked as `None`, and the 10-prediction early warning window is inactive (`False`).
### Openrouter
- Durum: FAILED
- Hata kodu: HTTP_401

> AI yorumları Python hesaplamalarının yerine geçmez; iki sağlayıcının aynı görüşte olması bağımsız doğrulama değildir.
> Misli oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
