# QUANTITATIVE RISK ENGINE V8 — Quick Start

## What the engine does

V8 analyzes football and basketball separately, using SportScore fixtures and team history. It reads odds directly from the iddaa.com public sportsbook feed. It does not log into iddaa.com, create a coupon, or place a bet.

## Non-negotiable gates

A match is eligible for an actionable candidate only when all relevant checks pass:

1. Exact sport, provider match ID, teams, competition and kickoff identity.
2. iddaa.com event-level MBS is exactly 1.
3. Data quality is at least 80/100.
4. Model probability is at least 70%.
5. A matching iddaa.com market price exists and its capture time is no more than 15 minutes old when the final report is assembled.
6. The selected market has positive expected value.
7. Monte Carlo, stress and bootstrap point estimates for that exact market must each be at least 70%, and the bootstrap 95% lower bound must also be at least 70%.
8. The fixture is still pre-match when its history and simulation work finish.

Unknown, ambiguous, expired or missing data fails closed. No fuzzy team matching is used. A missing candidate is reported as **no bet**, not silently replaced with a weaker selection.

## How to run

### Manual run

Before V8 is merged, GitHub's manual-dispatch button may not be available because GitHub only accepts `workflow_dispatch` for workflows present on the default branch. Feature-branch live validation is therefore triggered by the controlled push validation path; the repository maintainer does not need to edit code or start Actions manually for that check.

After V8 is merged into the default branch, a manual run can be started from **Actions** → **QUANTITATIVE RISK ENGINE V8 daily and manual analysis** → **Run workflow**, selecting the desired branch.

For normal operation, the daily schedule is set to 09:00 Europe/Istanbul. GitHub only runs scheduled workflows from the repository's default branch, so the schedule becomes active only after the V8 pull request is approved and merged into `main`.

## Where to read results

- `v8-runtime-state: reports/v8_latest.md` — concise latest run, candidate/no-candidate statuses and warnings.
- `v8-runtime-state: reports/v8_matches_latest.md` — detailed match-by-match analysis, model probabilities, simulation evidence and odds freshness.
- GitHub Actions run artifact — immutable run evidence uploaded with the run.
- Telegram — the latest analysis summary and any eligible manual-review candidates, if the configured Telegram secret is available.

## Before considering any candidate

A V8 candidate is a manual-review lead, not an instruction or a guarantee. Immediately before placing any wager, independently re-open the same match and market on iddaa.com and verify the current decimal price, the event-level MBS, event status and kickoff. A report's 15-minute capture window is a data-quality gate, not a guarantee that the price remains unchanged after publication.

Do not use a candidate if its price changed, the event was rescheduled/started, MBS is not 1, or the exact market cannot be selected. When the report says no candidate passed, do not substitute another market or lower the thresholds.

## Runtime and release

- Prediction and settlement records are append-only on `v8-runtime-state`.
- The engine does not place bets or change historical prediction rows.
- Keep PR #1 in draft until a successful live end-to-end run on the current feature-branch head has been reviewed.
- Do not merge the V8 PR into `main` without explicit release approval.
