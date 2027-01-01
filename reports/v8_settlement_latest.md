# V8 latest settlement reconciliation

- Generated: 2027-01-01T18:52:11.977834+00:00
- Status: SUCCEEDED
- Pending checked: 507
- Newly settled predictions: 124
- Remaining pending: 393
- Verified finished but not yet settled: 6
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 329}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 3089
- Market observations: 45514
- Overall Brier Score: 0.1967267837086706
- Overall Log Loss: 0.5700876779583194
- Overall accuracy: 0.6940721536230611
- Last-10 early-warning Brier Score: 0.20481963440819476
- Active calibrators: 41
- Calibrators promoted this checkpoint: 3

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 68
- Accepted finished results: 17
- Settled predictions: 11
- Still pending (all result sources): 64
- Validation errors: 0
- Pre-match recording gate skips: 6
- Detail lookups: 50 attempted; 4 verified; 27 unfinished/invalid; 19 mismatched; 0 failed
- Team-history rows seen: 709
- Team-history parseable finished rows: 6
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 433, "unknown": 47, "upcoming": 227}`
- Team-history raw sample: `{"away": "Benetton Treviso", "away_score": null, "away_slug": "benetton-treviso", "competition": "Lega Basket Serie A", "competition_slug": "lega-basket-serie-a", "home": "Pallacanestro Cantù", "home_score": null, "home_slug": "pallacanestro-cantu", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T16:30:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/benetton-treviso-vs-pallacanestro-cantu/"}`
- Team-history raw sample: `{"away": "Benetton Treviso", "away_score": null, "away_slug": "benetton-treviso", "competition": "Lega Basket Serie A", "competition_slug": "lega-basket-serie-a", "home": "Pallacanestro Cantù", "home_score": null, "home_slug": "pallacanestro-cantu", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/benetton-treviso-vs-pallacanestro-cantu/"}`
- Team-history raw sample: `{"away": "Pallacanestro Cantù", "away_score": null, "away_slug": "pallacanestro-cantu", "competition": "Lega Basket Serie A", "competition_slug": "lega-basket-serie-a", "home": "Virtus Bologna", "home_score": null, "home_slug": "virtus-bologna", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T18:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/pallacanestro-cantu-vs-virtus-bologna/"}`
- Team-history raw sample: `{"away": "Pallacanestro Cantù", "away_score": null, "away_slug": "pallacanestro-cantu", "competition": "Lega Basket Serie A", "competition_slug": "lega-basket-serie-a", "home": "Virtus Bologna", "home_score": null, "home_slug": "virtus-bologna", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/pallacanestro-cantu-vs-virtus-bologna/"}`
- Team-history raw sample: `{"away": "Pallacanestro Trieste", "away_score": null, "away_slug": "pallacanestro-trieste", "competition": "Lega Basket Serie A", "competition_slug": "lega-basket-serie-a", "home": "Pallacanestro Cantù", "home_score": null, "home_slug": "pallacanestro-cantu", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-17T16:30:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/pallacanestro-cantu-vs-pallacanestro-trieste/"}`

### Football
- Pending past kickoff: 439
- Accepted finished results: 51
- Settled predictions: 86
- Still pending (all result sources): 329
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 54 attempted; 0 verified; 21 unfinished/invalid; 21 mismatched; 12 failed
- Team-history rows seen: 894
- Team-history parseable finished rows: 8
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 631, "live": 1, "postponed": 41, "upcoming": 220}`
- Team-history raw sample: `{"away": "Queretaro FC", "away_score": null, "away_slug": "queretaro-fc", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Atlante FC", "home_score": null, "home_slug": "atlante-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/queretaro-fc-vs-atlante-fc/y0or5jh94kp9qwz/"}`
- Team-history raw sample: `{"away": "Atlante FC", "away_score": null, "away_slug": "atlante-fc", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Club Leon", "home_score": null, "home_slug": "club-leon", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-18T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/atlante-fc-vs-club-leon/2y8m4zhvj9k4ql0/"}`
- Team-history raw sample: `{"away": "Cruz Azul", "away_score": null, "away_slug": "cruz-azul", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Atlante FC", "home_score": null, "home_slug": "atlante-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-23T03:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/atlante-fc-vs-cruz-azul/pxwrxlhl1ok3ryk/"}`
- Team-history raw sample: `{"away": "Atlante FC", "away_score": null, "away_slug": "atlante-fc", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Rayados de Monterrey", "home_score": null, "home_slug": "rayados-de-monterrey", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-31T03:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/monterrey-vs-atlante-fc/318q66h80p9zqo9/"}`
- Team-history raw sample: `{"away": "Club Tijuana", "away_score": null, "away_slug": "club-tijuana", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Atlante FC", "home_score": null, "home_slug": "atlante-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-06T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/atlante-fc-vs-club-tijuana/4wyrn4hyenjeq86/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 16, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 31, "append_only_ledger_links_redundant_with_inline_id": 9, "eligible_linked_predictions": 29, "event_ids_from_append_only_ledger": 22, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 4, "linked_predictions_outside_provider_history_by_sport": {"basketball": 4}, "matched_event_ids": 16, "not_finished_events": 2, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-29", "provider_raw_records": 18, "result_date_candidates_by_sport": {"basketball": 2, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 3}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 2, "football": 1}, "result_request_errors": [], "result_requests": 3, "settled_predictions": 27, "sidecar_linked_predictions": 22, "status": "PARTIAL_HISTORY_WINDOW", "unlinked_pending_predictions": 377, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
