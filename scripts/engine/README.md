# QUANTITATIVE RISK ENGINE V8.0 — Core Architecture

This package is the modular V8.0 domain core and is currently exercised
end-to-end on the `v8.0-architecture` feature branch. The repository's
production/default branch remains unchanged until the V8 release is explicitly
approved and merged.

## Safety invariants

- One shared 80/100 constant gates quality scoring, sport models, simulations and prediction persistence.
- Previously persisted prediction records remain immutable; when the exact fixture has fresh iddaa.com prices, the current history/model/simulation is re-evaluated without appending or overwriting a duplicate record.
- AI is optional Gemini commentary only; it cannot override Python outputs or block report persistence.

- Only provider-issued match identifiers are accepted as fixture identities.
- A deterministic hash or team/time composite is not a provider match ID.
- Data-quality eligibility is fail-closed; scores below 80 cannot be eligible.
- Timestamps must be timezone-aware.
- Probability values must be finite and bounded; complete winner distributions
  must sum to 1.
- Pre-match records are append-only, idempotent per fixture/profile/model
  version, and never silently overwritten.
- Settlements are stored separately from pre-match predictions; result records
  require an explicit finished status and a verification timestamp no earlier
  than kickoff.
- Reconciliation is idempotent: already settled or voided predictions are not
  settled a second time.
- Results are joined by exact provider/sport/match identity first, then only by
  strict exact event or verified provider-slug equality; fuzzy matching is forbidden.
- Secrets are read from environment variables and must never be logged.
- The engine must distinguish a successful workflow execution from completed
  statistical analyses and simulations.

## Package map

- `config.py`: immutable runtime configuration and paths.
- `errors.py`: domain exception hierarchy.
- `schemas.py`: typed fixture, quality, and prediction records.
- `validation.py`: strict validation of untrusted provider/model values.
- `data/`: football and basketball fixture/result/history ingestion and
  data-quality scoring.
- `models/`: separate sport-specific prediction models.
- `simulation/`: Monte Carlo, stress testing, and bootstrap engines.
- `storage/predictions.py`: immutable pre-match JSONL persistence with a
  provider identity, idempotency key, simulation metadata, optional iddaa.com
  decimal odds, an independent minimum-probability gate and EV review status.
- `data/odds.py`: validated iddaa.com odds snapshots joined only by exact
  sport/provider/provider-issued match ID. Manual and Dino odds are limited to
  15 minutes of age; stale, malformed and duplicate IDs are rejected; missing
  odds never produce an EV or value claim.
- `storage/settlements.py`: fetches explicitly finished football and
  basketball results through SportScore, matches them to pre-match predictions,
  records market outcomes and Brier-score observations, supports explicit VOID
  records, and keeps append-only settlement history.
- `learning/metrics.py`: Brier score, log loss, threshold accuracy, calibration
  bins, and breakdowns by sport, league, and market.
- `learning/engine.py`: joins immutable predictions to settlements, writes
  evaluation history, and gates bounded parameter candidates on a separate
  holdout set. It supports versioned deployment and rollback; it never edits
  Python source. Ten settled predictions are an early-warning window, not
  sufficient evidence for automatic promotion.

## External integrations

- `integrations/ai.py`: one optional Gemini commentary client with explicit authentication,
  bounded timeouts, typed status results, and AI-as-commentary safeguards.
- `integrations/telegram.py`: Telegram delivery with safe message splitting
  and explicit delivery status.
- `integrations/reporting.py`: deterministic daily reporting with AI commentary
  clearly separated from Python statistics.
- `reports/v8_matches_latest.md`: durable match-by-match deterministic output.
  `reports/v8_latest.md` is the compact operational summary.
- `integrations/pipeline.py`: coordinates result reconciliation, learning
  metrics, AI review, report persistence, and Telegram delivery.
- `runner.py` and `scripts/run_v8.py`: V8 daily orchestration from SportScore
  ingestion through quality gating, sport-specific models, simulations,
  append-only prediction storage, settlement reconciliation, learning,
  AI commentary, report writing, and Telegram notification.
- `.github/workflows/v8-full-tests.yml`: compile and execute the complete
  test suite on the V8 branch and PRs to main.
- `.github/workflows/v8-manual-analysis.yml`: daily 09:00 Europe/Istanbul and
  manually triggered V8 end-to-end run. The daily schedule activates when the
  V8 workflow is merged into GitHub's default branch; V7.3 is manual-only.

## Local test command

Install project dependencies from `requirements.txt`, then run the same suite as
CI:

```bash
python -m compileall -q scripts tests
python -m pytest -q
```
