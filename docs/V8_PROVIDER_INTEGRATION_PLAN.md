# V8.0 provider integration — implementation and release gates

**Repository:** `yusuftaskin0/Para-Kazanma`  
**Working branch:** `v8.0-architecture`  
**Pull request:** #1 — draft/open, not merged.  
**Runtime state:** `v8-runtime-state` (append-only).  
**Production:** `main` remains unchanged.

## Confirmed implementation

1. SportScore fixture data is fetched once per sport and the same fixture records feed both odds matching and model analysis.
2. Dino Markets queries use only the `iddaa_tr` bookmaker key.
3. `/books` and `/leagues` catalogues are checked before event-price requests.
4. League matching is exact against the live provider catalogue or a documented alias. The 21 Dec 2026 live catalogue verified these aliases:
   - `Saudi Arabia Division 1` → `saudi_arabia_first_division`
   - `Oman Professional League` → `oman_professional_league`
   - `Tanzanian Premier League` → `tanzania_premier_league`
   - `Kenyan Premier League` → `kenya_premier_league`
5. Event mapping requires sport, league, exact normalized home/away names, and kickoff within 60 seconds. Fuzzy name matching is not used.
6. Only `iddaa_tr`, game-period, main, unpaused and fresh markets are accepted.
7. Dino quote and response freshness are capped at 15 minutes. Manually captured iddaa.com snapshots are also capped at 15 minutes.
8. Price requests are bounded by a 60-event budget and 20 league queries per run.
9. API failures may fall back only to a fresh, validated manual `data/iddaa_odds.json` snapshot. A successful Dino response that lacks a fixture or market does not silently substitute another bookmaker or stale price.
10. Live workflow runs are serialized without cancelling an in-progress analysis, preserving the append-only runtime-state write.

## Catalogue coverage and unsupported leagues

The zero-price Dino catalogue probe on 21 Dec 2026 confirmed 153 book entries, the `iddaa_tr` key, and 312 supported game-league entries. The previous live analysis reported 0 priced fixtures after 9 league queries. Inspection of the live catalogue confirmed exact codes for four of the previously unmapped competitions and those mappings are now covered by unit tests.

The same catalogue did **not** provide a verified entry for Ethiopia Premier League, Ethiopian Higher League, SAR L, or UAE U19 Cup. Those competitions remain unmapped and are intentionally excluded from price matching. A similar-looking league code is not an acceptable substitute.

A one-event live smoke was run against the catalogue-verified `saudi_arabia_first_division` code on 21 Dec 2026. Dino returned a current response (`as_of` age 0 seconds) but **zero events** for that league/date window, so there were no prices or usable markets to validate. The smoke is deliberately capped at one priced event and did not relax the 15-minute freshness rule. This confirms a current API response for that league query; it does not prove that the alias joins to a current SportScore fixture or that the provider has a fresh usable price.

## Latest full live run evidence (21 Dec 2026)

Action #44 completed successfully:
- Football fixtures: 750; basketball fixtures: 209.
- New pre-match predictions: 7; quality-blocked fixtures: 6; analysis errors: 0.
- New settlements: 20.
- Dino odds coverage: 0 priced fixtures; 9 league queries; no usable odds snapshot.
- EV/value was not calculated and no betting candidate was presented.
- 49 past-kickoff predictions remained unsettled (23 football, 26 basketball).
- Telegram delivery and append-only runtime-state persistence succeeded.

This is a successful software execution, **not** proof that live odds coverage or predictions are complete. Subsequent changes add root-cause counters for unmapped leagues, event/team/kickoff mismatch, stale markets and unusable markets; those counters appear in the deterministic reports. The newly mapped leagues still need a future permitted live odds check to verify real prices and event matching.

## Price parity and value safety

The presence of `iddaa_tr` does not prove that every third-party quote equals the price shown in the iddaa.com app, including Kral Oran or special offers.

The default remains fail-closed:
- Dino snapshots are tagged `dino.markets:iddaa_tr` and `parity_verified=false`.
- Raw quotes and their source are persisted and displayed in match reports.
- Until parity is verified, expected value and value-candidate review remain disabled.
- Directly captured manual iddaa.com snapshots are treated as the manual source, but only while no older than 15 minutes.
- `IDDAA_DINO_PARITY_VERIFIED` defaults to `false`; do not enable it until the same events and exact markets/prices have been directly compared against iddaa.com.

## CI and release gates

- Python compilation and the complete test suite must pass on the feature branch and PR.
- The push-time Dino catalogue probe checks authentication and league/book coverage without requesting prices.
- The SportScore contract probe is read-only and tests current feed/identity fields.
- A manual live V8 run is a separate operation. It may request prices, append runtime state and send Telegram messages; provider credits may be consumed.
- After any permitted live run, review fixture counts, exact odds matches, skipped leagues/markets, provider errors, quality gates, simulation totals, prediction records, settlement diagnostics, saved reports and notification status.
- Compare real same-event, same-market quotes with iddaa.com before enabling the parity flag.
- No automatic betting, account login, coupon creation/submission or production deployment is performed.
- Do not merge PR #1 or modify `main` without explicit user approval.
