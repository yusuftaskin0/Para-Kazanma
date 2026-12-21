# V8.0 provider integration — implementation and release gates

**Repository:** `yusuftaskin0/Para-Kazanma`  
**Working branch:** `v8.0-architecture`  
**Pull request:** #1 — draft/open, not merged.  
**Runtime state:** `v8-runtime-state` (append-only).  
**Production:** `main` remains unchanged.

## Implemented

1. SportScore supplies football and basketball fixtures; fixture identities require provider-issued IDs and strict sport/provider/event checks.
2. The SportScore request scheduler now releases its shared lock while waiting for the configured request slot. The minimum request interval is preserved and a concurrency regression test covers lock contention.
3. Odds are fetched directly from `sportsbookv2.iddaa.com` for football (`st=1`) and basketball (`st=2`). V8 no longer uses Dino Markets in its live odds path.
4. The live iddaa.com feed returns event IDs, kickoff timestamps, competition IDs, home/away names, event `mbc`, and market/outcome prices. The competition catalogue and market-code catalogue are checked by a read-only GitHub Actions probe.
5. Direct price joins require exact normalized home/away names, exact competition name or explicit alias, and kickoff within 60 seconds. Multiple candidate events are quarantined. Fuzzy matching is not used.
6. Event-level `mbc=1` is required. This is the minimum-bet-count field exposed in the event feed; market-specific MBS is not separately exposed by the feed response and is not claimed as independently verified.
7. Mapped markets: football `1_1` result, `2_101` totals, `2_89` BTTS, `2_92` double chance; basketball `1_2` winner including overtime, `2_113` handicap including overtime, and `2_114` totals including overtime.
8. Because the event feed does not expose a per-market `updated_at`, V8 records the fetch time and limits the snapshot's intended use to 15 minutes. This is an observation-time limit, not a claim about the provider's internal market update timestamp.
9. Optional explicit aliases are supplied through `IDDAA_COM_LEAGUE_MAP_JSON` (SportScore competition → iddaa.com competition) and `IDDAA_COM_TEAM_MAP_JSON` (iddaa.com team → SportScore team). No generic suffix stripping or fuzzy name scoring is allowed.
10. If the direct feed fails or produces no MBS=1 fixture price, only a fresh, validated manual `data/iddaa_odds.json` snapshot may be used as a fallback. Partial direct results are not silently merged with a differently timed manual snapshot.
11. Past predictions are reconciled by exact provider identity. A separate workflow appends only confirmed finished scores to `v8-runtime-state`; it never changes prediction rows or forces unresolved events to settle.

## Live iddaa.com contract evidence

The read-only probe completed successfully on 21 Dec 2026:
- Competition catalogue: 282 entries.
- Football event feed: 137 returned; 135 upcoming events with markets.
- Basketball event feed: 133 returned; 133 upcoming events with markets.
- Market configuration catalogue returned known result, total, BTTS, double-chance, basketball winner, handicap and total codes.
- This proves endpoint access and response shape, not fixture-level coverage.

## Exact-match coverage after live-verified aliases

The first read-only comparison against 946 persisted upcoming SportScore fixtures returned zero price joins. Same-kickoff diagnostics exposed three competition-name differences and several exact team-name differences. Only aliases supported by a unique same-event, same-kickoff pair were added.

The next live probe returned:
- 946 persisted upcoming SportScore fixtures considered.
- 268 iddaa.com events (both sports).
- 227 events excluded because event-level `mbc` was not 1.
- 41 MBS=1 events remained.
- 10 exact event identities matched: 9 football and 1 basketball.
- 115 market prices mapped across those 10 fixtures.
- 0 remaining competition mismatches; 31 MBS=1 events still had team-name mismatches or no exact SportScore fixture.
- 11 explicit team alias applications; no fuzzy matching and no kickoff tolerance increase.

This is a measurable improvement, but not full odds coverage. The 9 matched events are suitable for same-event/same-market iddaa.com price analysis; the remaining unmatched events stay without odds and cannot generate EV/value. The market feed still lacks per-market update timestamps.

## Verified settlement progress

The append-only reconciliation workflows verified and persisted 32 new football results:
- 32/32 used exact provider identity.
- 0 used strict-name fallback.
- 32 records appended to `data/settlements.jsonl`.
- No basketball result was provider-confirmed as finished in those passes.

The runtime branch now contains 466 total settlements and 53 past-kickoff predictions still awaiting verified results (29 football, 24 basketball). The latest reconciliation checked 54 candidates and appended one additional verified result; the remaining 53 stay pending. The unresolved queue is rechecked every six hours; no result is fabricated or force-settled.

## Latest full V8 live run before direct iddaa.com integration (21 Dec 2026)

Action #45 completed successfully:
- Football fixtures: 711; basketball fixtures: 209.
- Existing predictions skipped: 916; quality-blocked fixtures: 4; analysis errors: 0.
- New predictions: 0; Monte Carlo, stress and bootstrap simulations: 0.
- Dino odds coverage: 1 priced fixture out of 920, with price parity unverified.
- 18 settlements were newly written in that run; the later verified-settlement pass appended 30 more.
- EV/value remained closed.

No full manual V8 analysis has been triggered after the direct iddaa.com adapter was added. The exact-match probe currently reports zero price joins, so EV/value must remain closed until a future probe shows verified matches.

## CI and release gates

- Latest full test suite: **205 passed**; Python compilation succeeded.

- Python compilation and the full test suite must pass on the feature branch and PR.
- The direct iddaa.com probe must show live contract validity and a nonzero, audited exact fixture/market match count before odds coverage is called solved.
- The SportScore probe must continue to validate current provider identity contracts.
- Settlement workflow may append only provider-confirmed finished results; unresolved statuses stay pending.
- Minimum data quality remains 80/100 and minimum model probability remains 70%.
- No automatic betting, account login, coupon creation/submission or production deployment is performed.
- Do not merge PR #1 or modify `main` without explicit user approval.
