# V8.0 Live Provider Integration — Blocker and Recovery Plan

**Status:** LIVE VALIDATION IN PROGRESS — keep V8 separate from scheduled production until all release checks pass.  
**Branch:** `v8.0-architecture`  
**Latest inspected live run:** GitHub Actions run `50644003186` (V8 manual analysis #26, 2026-12-20).

## Verified observations

- Python compilation and the complete test suite passed: **72 passed**.
- The live run failed before analysis because both football and basketball fixture ingestion raised `IdentityError`.
- The failing provider records exposed fields including `home`, `away`, `competition`, `home_slug`, `away_slug`, `competition_slug`, and `s`; the diagnostic did not show any of the identity keys currently accepted by V8 (`id`, `match_id`, `matchId`, `fixture_id`, `fixtureId`, `pk`).
- The meaning of `s` has **not** been verified. It must not be treated as a match ID.
- The configured `SPORT_SCORE_API_KEY` was empty in the run, but SportScore's public developer documentation says its public widget endpoints do not require an API key. The empty key is not an established cause.
- The V8 manual workflow successfully saved the run log/report state to this branch. The latest branch head after that run is `b3f45c95ef42742b336d3d1c196bd08a45eeae73`.

## Non-negotiable identity rule

Never derive a match identity from team names, team slugs, competition, date/time, a hash, array position, or an undocumented field. A provider-issued identifier must be read from a documented response field and retained exactly. If the provider cannot supply one, reject the record and keep the quality gate closed.

## Recovery work — execute in this order

1. **Capture provider contracts safely.** Add a small, opt-in provider contract probe that records only endpoint, HTTP status, top-level JSON keys, record keys, and JSON value types. Do not log API keys, headers, personal data, or full match payloads.
2. **Inspect documented endpoints separately.** Probe:
   - `GET /api/v1/fixtures/?sport=football|basketball&date=YYYY-MM-DD&status=upcoming`
   - `GET /api/widget/matches/?sport=football|basketball&limit=...`
   - `GET /api/widget/team/?sport=...&slug=...`
   - `GET /api/widget/match/?sport=...&id=<documented-id>` only after a real ID has been obtained.
3. **Confirm the exact ID field from the live provider response and its current OpenAPI contract.** Do not infer semantics from short field names. If fixture summaries omit IDs, determine whether the documented detail endpoint provides an exact, unambiguous ID mapping; verify teams and kickoff before accepting it.
4. **Implement a provider adapter.** Keep raw provider payloads, normalize football and basketball separately, preserve exact provider IDs, handle missing fields explicitly, and avoid silently dropping or relabeling records.
5. **Add fixture-based tests from redacted, real provider samples.** Cover football, basketball, nested envelopes, missing IDs, unknown fields, malformed timestamps, duplicate IDs, and ambiguous detail matches.
6. **Run checks in order:** compile, full pytest, provider contract probe, live ingestion, quality scoring. Only data quality >= 75/100 may proceed to modeling.
7. **Run the full V8 pipeline only after live ingestion is proven.** Verify Monte Carlo, stress test and bootstrap execution counts from actual runtime logs; never report configured counts as completed counts.
8. **Review output and persisted records.** Confirm prediction identity, timestamps, provider provenance, reports, settlement path, and no duplicate records.
9. **Deployment gate.** Keep the scheduled V7.3 workflow untouched until V8 has a successful live end-to-end run and its report is reviewed. Then update the PR and request explicit approval before merging.

## Current safeguards

- Strict provider-issued match identity remains enabled.
- Minimum data quality is 75/100 and is shared by quality scoring, sport models, simulations and persistence.
- OpenRouter was removed from the V8 code path; Gemini remains optional commentary only. The scheduled V7.3 pipeline remains separate and unchanged.
- Run #26 wrote 261 new settlements and evaluated 263 cumulative settled predictions, including two earlier settlements.
- Result-feed rows and direct detail lookups are separate diagnostic categories; the combined total must not be mistaken for raw feed rows.
- Exact event/profile/model duplicate protection prevents fresh duplicate predictions even when provider IDs differ; historic append-only records are retained.
- The V7.3 scheduled production workflow remains unchanged.
- PR #1 remains open and unmerged.
- The latest successful test suite is not evidence that live provider ingestion works.

## External contract references

- SportScore developer portal: https://sportscore.com/developers/
- SportScore OpenAPI: https://sportscore.com/developers/openapi.yaml
- Official SportScore Python client: https://github.com/Backspace-me/sportscore-py

SportScore's public/free API terms also request a visible `Powered by SportScore` dofollow attribution link on pages that render its data. Confirm the project's intended usage and add attribution where applicable before publishing a user-facing data view.
