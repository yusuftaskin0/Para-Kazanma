# QUANTITATIVE RISK ENGINE V8 — Quick Start

## What the engine does

V8 analyzes football and basketball separately, using SportScore fixtures and team history. It reads odds directly from the iddaa.com public sportsbook feed. It does not log into iddaa.com, create a coupon, or place a bet.

## Non-negotiable gates

A match is eligible for an actionable candidate only when all relevant checks pass:

1. Exact sport, provider match ID, teams, competition and kickoff identity.
2. iddaa.com event-level MBS is exactly 1.
3. Data quality is at least **75/100**.
4. Model probability is at least **70%**.
5. A matching iddaa.com market price exists and its capture time is no more than 15 minutes old when the final report is assembled.
6. The selected market has positive expected value.
7. Monte Carlo, stress and bootstrap point estimates for that exact market must each be at least 70%, and the bootstrap 95% lower bound must also be at least 70%.
8. The fixture is still pre-match when its history and simulation work finish.

Unknown, ambiguous, expired or missing data fails closed. No fuzzy team matching is used. A missing candidate is reported as **no bet**, not silently replaced with a weaker selection.

## How to run

### Manual run

The V8 workflow is available on the default branch. Start a manual run from **Actions** → **QUANTITATIVE RISK ENGINE V8 daily and manual analysis** → **Run workflow**. Select the intended branch and verify it before starting.

For normal operation, the daily schedule is set to 09:00 Europe/Istanbul (06:00 UTC).

## Where to read results

- `v8-runtime-state: reports/v8_latest.md` — concise latest run, candidate/no-candidate statuses and warnings.
- `v8-runtime-state: reports/v8_matches_latest.md` — detailed match-by-match analysis, model probabilities, simulation evidence and odds freshness.
- GitHub Actions run artifact — immutable run evidence uploaded with the run.
- Telegram — the latest analysis summary and any eligible manual-review candidates, if the configured Telegram secret is available.

## Historical settlement

- The verified settlement worker runs every six hours and appends only provider-verified finished results.
- Finished-feed matches are processed before detail lookups; feed-matched predictions are excluded from the detail API queue.
- Detail lookups are capped at 40 requests per sport per run. Because one prediction can require both an ID and a URL-slug lookup, no more than 20 pending fixtures are selected in one rotating batch.
- Rotating batches advance through the pending list instead of repeatedly sampling the same first group. The report shows selected candidates, distinct matches queried, API requests used and predictions deferred to a later run.
- A past prediction stays pending when its result cannot be confirmed. A missing or delayed result is never converted into a guessed settlement.

## Learning and calibration

- Every new block of 10 distinct, provider-verified settled predictions triggers a performance checkpoint; duplicate runs do not duplicate the checkpoint.
- The report tracks cumulative 30/50/75/100 settled-match milestones with Brier, log-loss and accuracy. These market metrics remain separate from the hit rate of picks that passed every betting gate.
- Probability calibration requires at least 30 training fixtures plus 30 later chronological holdout fixtures per market and a holdout log-loss improvement of at least 0.005.
- Raw model probabilities are stored separately from calibrated probabilities. Calibration never relaxes quality, probability, MBS, odds-freshness, or simulation gates.

## Before considering any candidate

A V8 candidate is a manual-review lead, not an instruction or a guarantee. Immediately before placing any wager, independently re-open the same match and market on iddaa.com and verify the current decimal price, the event-level MBS, event status and kickoff. A report's 15-minute capture window is a data-quality gate, not a guarantee that the price remains unchanged after publication.

Do not use a candidate if its price changed, the event was rescheduled/started, MBS is not 1, or the exact market cannot be selected. When the report says no candidate passed, do not substitute another market or lower the thresholds.

## Runtime and release

- Prediction and settlement records are append-only on `v8-runtime-state`.
- The engine does not place bets or change historical prediction rows.
- The production daily workflow runs from `main`; feature changes must pass the full test suite and current-head live validation before release.
