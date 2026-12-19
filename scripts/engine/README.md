# QUANTITATIVE RISK ENGINE V8.0 — Core Architecture

This package is the new, modular domain core. The V7.3 runner remains the active
entry point during the migration; no production behavior is switched to V8.0
until its replacement modules and integration tests are complete.

## Safety invariants

- Only provider-issued match identifiers are accepted as fixture identities.
- A deterministic hash or team/time composite is not a provider match ID.
- Data-quality eligibility is fail-closed; scores below 80 cannot be eligible.
- Timestamps must be timezone-aware.
- Probability values must be finite and bounded; complete winner distributions
  must sum to 1.
- Pre-match records are append-only, idempotent per fixture/profile/model
  version, and never silently overwritten.
- Settlements are stored separately from pre-match predictions.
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
  provider identity, idempotency key, simulation metadata, and optional odds.
- Future stages add result settlement, learning, reporting, and integrations.

## Local test command

Install project dependencies from `requirements.txt`, then run:

```bash
python -m unittest discover -s tests -v
```
