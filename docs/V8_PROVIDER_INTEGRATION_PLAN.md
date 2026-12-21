# V8.0 provider integration — current implementation and release gates

**Repository:** `yusuftaskin0/Para-Kazanma`  
**Working branch:** `v8.0-architecture`  
**Pull request:** #1 — draft/open, not merged.  
**Production:** `main` and the scheduled V7.3 workflow remain untouched.

## Confirmed previous failures

The earlier full-test run failed one stale assertion in `tests/test_integrations.py`: the test expected the old Misli label while the report emitted `iddaa.com`. The V8 manual workflow stopped at the compile/test gate and did not reach the live runner.

The report assertion was aligned. Full V8 test suite run #142 (`50701327460`) completed successfully, including compile, pytest, and the Dino credentials/catalogue step. SportScore provider contract probe #107 (`50701327504`) also completed successfully.

## Implemented provider path

1. SportScore fixture data is fetched once per sport and the same fixture records feed both odds matching and model analysis.
2. Dino Markets API queries use only the `iddaa_tr` bookmaker key.
3. `/books` and `/leagues` catalogues are checked before requesting event prices.
4. League matching is exact by provider catalogue name or an explicit `DINO_LEAGUE_MAP_JSON` repository variable. Unknown competitions are skipped, not guessed.
5. Event mapping requires sport, league, exact normalized home/away team names, and kickoff within 60 seconds. Fuzzy name matching is not used.
6. Only `iddaa_tr`, game-period, main, unpaused and fresh markets are accepted.
7. Price requests are bounded by the event budget and league-query budget. The current manual workflow uses 60 events and 20 league queries.
8. API failures may fall back only to a fresh, validated manual `data/iddaa_odds.json` snapshot. A successful Dino response that lacks a fixture or market does not silently substitute an alternate bookmaker or stale price.

## Price parity and value safety

The presence of an `iddaa_tr` feed does not independently prove that every third-party quote equals the price shown in the iddaa.com app, including Kral Oran or special offers.

The default is fail-closed:
- Dino snapshots are tagged `dino.markets:iddaa_tr` and `parity_verified=false`.
- Raw quotes and their source are persisted and displayed in match reports.
- Until parity is verified, the assessment is `ODDS_SOURCE_PARITY_UNVERIFIED`; edge, expected value and `VALUE_CANDIDATE_REVIEW` remain disabled.
- Directly captured manual iddaa.com snapshots retain their `manual_iddaa_com` verified default.
- The manual workflow reads `IDDAA_DINO_PARITY_VERIFIED` from a repository variable; if it is not set, it defaults to `false`. Enable it only after comparing live sample prices against iddaa.com for the relevant sports and market types.

## Credential and API verification evidence

- DINO authentication and availability of `iddaa_tr` passed in the zero-price catalogue step in run #142.
- The probe used `/books` and `/leagues`; it did not request event prices or spend odds credits.
- SportScore provider-contract probe #107 passed.
- The full live V8 analysis workflow has not been run against current fixtures as part of this repair. Live odds coverage, market mapping, simulations, runtime-state persistence, and Telegram delivery therefore remain unverified until a separately approved manual analysis run.

## Release gates

- Full feature-branch CI must pass after each code change.
- A manual live analysis is a separate operation and must be explicitly approved because it runs the full engine, writes persisted runtime state and may send Telegram messages; odds requests may consume provider credits.
- Review fixture counts, exact odds matches, skipped leagues/markets, provider errors, data-quality gates, simulation totals, prediction records, settlement diagnostics, saved reports, and notification statuses.
- Compare several real events and the same market prices against iddaa.com before enabling the parity variable.
- No automatic betting, account login, coupon creation/submission, or schedule is added.
- Do not merge PR #1 or modify `main` without explicit user approval.

## Workstream ownership map

- **Provider/API:** credentials, provider catalogue, read-only odds client, retry and budget controls.
- **Data integrity:** SportScore identity, exact league/team/kickoff matching, stale and ambiguous quote rejection.
- **Model/storage:** odds provenance and fail-closed EV gating until parity is verified.
- **CI/security:** compilation, unit tests, zero-price credential probe, secret-safe diagnostics.
- **Operations/docs:** runbook, provider credit boundaries, live-test release gates.

These are separate review workstreams. The connected GitHub tooling does not expose an autonomous agent-spawning runtime, so no claim is made that independent agents executed these tasks.
