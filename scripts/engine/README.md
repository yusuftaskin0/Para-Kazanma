# QUANTITATIVE RISK ENGINE V8 — Production architecture

This package contains the modular production V8 engine on the `main` branch. The separate `v8-runtime-state` branch stores append-only predictions, settlements, research cache, learning history and reports.

## Production invariants

- Data quality is gated at **75/100** and the minimum market probability is **70%**.
- Per-fixture defaults are Monte Carlo 500,000, stress 250,000 and bootstrap 50,000.
- Only direct iddaa.com prices from the `sportsbookv2` feed or a fresh, validated manual iddaa.com snapshot can enter EV evaluation.
- Only event-level **MBS=1** prices can be used. No missing price, market, result, timestamp or identity is inferred.
- Direct iddaa.com fixture matching uses strict sport, team, competition and kickoff identity checks. Ambiguous joins fail closed.
- A successful Action means the code completed; it does not mean a playable bet or proven model edge exists.

## Package map

- `config.py`: immutable environment-driven production configuration.
- `data/football.py`, `data/basketball.py`: SportScore fixture, result and team-history ingestion.
- `data/iddaa_com.py`: read-only iddaa.com event, detail and MBS-aware odds adapter.
- `data/iddaa_results.py`: secondary result lookup through exact iddaa event identifiers.
- `data/dino_markets.py`: read-only third-party `iddaa_tr` market adapter and catalogue probes. Its prices are not authorized for EV without separate source-parity and MBS verification.
- `integrations/research.py`: Gemini Google Search grounded research with per-fixture citations, six-hour successful-result cache and resumable round-robin queue. Research is advisory; it cannot supply prices, probabilities, EV or verified settlement records.
- `models/`: separate football and basketball models.
- `simulation/`: Monte Carlo, stress and bootstrap engines.
- `storage/predictions.py`: append-only prediction storage and exact market-price parity gates.
- `storage/settlements.py`: append-only, identity-verified results and settlement storage.
- `learning/`: Brier score, log-loss, calibration, chronological holdout and evidence gates.
- `runner.py` and `scripts/run_v8.py`: daily orchestration and reporting.
- `.github/workflows/v8-full-tests.yml`: compile and complete test suite.
- `.github/workflows/v8-manual-analysis.yml`: scheduled and manual read-only analysis, reporting and runtime-state persistence; includes a read-only direct-iddaa.com versus Dino iddaa_tr shadow price-parity audit.
- `scripts/probe_dino_iddaa_parity.py`: compares third-party mirror prices only against direct official MBS=1 event-detail prices; its output is diagnostic and explicitly keeps parity/EV authorization false.

## Research and odds coverage reporting

Research coverage, iddaa.com MBS=1 event matching, and all-fixture price coverage are separate measures. A fixture without an iddaa.com MBS=1 price is not assigned a third-party bookmaker's value. Gemini quota errors are reported and the research cursor advances after retryable failures so later fixtures are not permanently starved across runs. The queue does not bypass provider quotas; complete research requires the external search provider to accept the requests.

## Local validation

```bash
python -m compileall -q scripts tests
python -m pytest -q
```
