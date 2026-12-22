# V8.0 provider integration — implementation and release gates

**Repository:** `yusuftaskin0/Para-Kazanma`  
**Working branch:** `v8.0-architecture`  
**Pull request:** #1 — draft/open, not merged.  
**Runtime state:** `v8-runtime-state` (append-only).  
**Production:** `main` remains unchanged pending explicit release approval.

## Implemented and verified

1. SportScore supplies football and basketball fixtures and team history. The models and simulation engines are sport-specific.
2. Provider-issued fixture IDs, sport and provider identity are mandatory. Team/competition/kickoff fields are checked; ambiguous or mismatched identities fail closed.
3. Odds are fetched directly from `sportsbookv2.iddaa.com` for football (`st=1`) and basketball (`st=2`). V8's live odds path does not substitute another bookmaker.
4. The direct iddaa.com contract probe verifies event feeds, competition catalogue and market-code configuration. The latest CI push check succeeded; the Dino catalog probe returned 153 bookmaker records and 313 supported game leagues.
5. Event-level `mbc=1` is mandatory. The feed does not expose a separate per-market MBS or market-level `updated_at`; the report explicitly documents this limitation.
6. Odds joins require exact sport, competition (or a reviewed explicit alias), home/away teams (or reviewed competition-scoped aliases), and kickoff within five minutes. No fuzzy name scoring, suffix stripping or guessed crosswalks are used.
7. Supported markets include football result, totals, BTTS and double chance; basketball winner, handicap and totals. A price is only attached to the exact model market and line.
8. The source fetch timestamp is recorded. The 15-minute freshness limit is rechecked at final report time and before a candidate is surfaced. It is an observation-time bound, not a claim that the feed supplies per-market timestamps.
9. Direct-feed partial matches are not silently mixed with a differently timed manual snapshot. Manual fallback requires exact provider match ID, a literal integer `mbs: 1`, valid market prices and a fresh capture timestamp.
10. Existing prediction rows remain immutable. Re-analysis with fresh odds does not create duplicate predictions or rewrite the original record.
11. Candidate gates require MBS=1, exact selected-market quote, data quality >=80/100, model probability >=70%, positive EV, a future pre-match kickoff, and independent Monte Carlo/stress/bootstrap evidence. The bootstrap 95% lower bound must also clear 70%.
12. AI commentary is optional and cannot modify model calculations. Telegram delivery reports an explicit status.
13. Verified finished results are appended separately. Exact provider identity is preferred; strict event/slug fallback is allowed only when all required identity fields match. No result is force-settled.

## Latest live iddaa.com match evidence — 22 Dec 2026

V8 live run #61 ([GitHub Actions](https://github.com/yusuftaskin0/Para-Kazanma/actions/runs/51093480115)) completed successfully on feature head `d6b29069739536543e90015b475847b383ca785e`.

- 305 iddaa.com events returned.
- 265 events excluded because event-level MBS was not 1.
- 14 exact fixture identities matched from 949 future SportScore fixtures.
- 120 market prices mapped.
- 21 explicit, competition-scoped team aliases applied.
- 0 unresolved team-name mismatches, 0 kickoff mismatches and 0 ambiguous matches.
- 9 events had no SportScore fixture at the same kickoff; 17 had no exact same-time/competition fixture.
- Price coverage was 14/949 (1.5%). This is a real limitation of the current provider overlap, not a reason to relax identity checks.

The live report showed:
- 702 football and 252 basketball fixtures ingested.
- 14 eligible fixtures re-evaluated with current iddaa.com prices.
- 9 quality-blocked fixtures; 0 analysis errors.
- 7,000,000 Monte Carlo, 3,500,000 stress-test and 700,000 bootstrap iterations recorded.
- 2 previously pending predictions settled in this run.
- Telegram delivery succeeded.
- No candidate passed every gate; the engine correctly recommended no bet.

One illustrative near-candidate, Inter Milan–Lazio BTTS Yes, had model probability 74.5%, iddaa.com price 1.35 and EV +0.0061 per unit. It was rejected because the bootstrap 95% lower bound was 65.3%, below the required 70%. This is a deliberate safety rejection, not a missed recommendation.

## Settlement reconciliation

The 22 Dec live report still showed 73 past-kickoff predictions without a verified result (48 football, 25 basketball). The provider detail lookups returned a mix of postponed, delayed, not-started, invalid/incomplete and request-failed responses. These remain pending; no score is inferred. The separate reconciliation workflow checks every six hours after it is active on the default branch, and V8's daily runner also performs reconciliation. Old records are not marked settled merely because kickoff passed.

## Test and workflow evidence

- Latest feature push full suite: **254 passed, 5 subtests passed**.
- Latest PR full suite: **254 passed, 5 subtests passed**.
- Python compilation succeeded.
- Latest live V8 run #61 completed successfully, including persistence and artifact upload.
- Runtime artifact: `v8-run-61` (uploaded by run #51093480115).

## Release gates / remaining operational constraints

- PR #1 remains draft and unmerged. GitHub scheduled workflows only run from the repository default branch, so V8's 09:00 Europe/Istanbul daily schedule and six-hour settlement schedule do not become active until the PR is approved and merged into `main`.
- The current live odds overlap is limited to 14 of 949 future SportScore fixtures. Do not relax MBS, identity, freshness or market checks to inflate coverage.
- The 73 historical pending results require provider-confirmed completion or postponement/cancellation details; unresolved records must stay pending.
- The core Poisson model transparently lacks xG, league-strength, lineup/injury and opponent-strength adjustments where those data are not available. Missing data are not fabricated.
- The system reads public odds and produces reports only. It does not log into iddaa.com, create coupons or place bets.
- Do not merge PR #1 or modify `main` without explicit user approval.
