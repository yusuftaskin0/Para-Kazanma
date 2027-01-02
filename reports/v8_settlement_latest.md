# V8 latest settlement reconciliation

- Generated: 2027-01-02T12:52:13.506031+00:00
- Status: SUCCEEDED
- Pending checked: 454
- Newly settled predictions: 5
- Remaining pending: 508
- Verified finished but not yet settled: 4
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 345}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 3181
- Market observations: 46858
- Overall Brier Score: 0.19698407879243626
- Overall Log Loss: 0.5709658694788065
- Overall accuracy: 0.6940543770540782
- Last-10 early-warning Brier Score: 0.21998904091247365
- Active calibrators: 41
- Calibrators promoted this checkpoint: 0

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 100
- Accepted finished results: 4
- Settled predictions: 0
- Still pending (all result sources): 102
- Validation errors: 0
- Pre-match recording gate skips: 4
- Detail lookups: 46 attempted; 3 verified; 29 unfinished/invalid; 14 mismatched; 0 failed
- Team-history rows seen: 987
- Team-history parseable finished rows: 1
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 617, "live": 5, "unknown": 35, "upcoming": 329}`
- Team-history raw sample: `{"away": "Southern Jaguars", "away_score": null, "away_slug": "southern-jaguars", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Texas Southern Tigers", "home_score": null, "home_slug": "texas-southern-tigers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T22:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/southern-vs-texas-southern-1/"}`
- Team-history raw sample: `{"away": "Grambling Tigers", "away_score": null, "away_slug": "grambling-tigers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Texas Southern Tigers", "home_score": null, "home_slug": "texas-southern-tigers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-05T01:30:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/texas-southern-vs-grambling/"}`
- Team-history raw sample: `{"away": "Texas Southern Tigers", "away_score": null, "away_slug": "texas-southern-tigers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Arkansas-Pine Bluff Golden Lions", "home_score": null, "home_slug": "arkansas-pine-bluff-golden-lions", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T06:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/university-of-arkansas-at-pine-bluff-vs-texas-southern/"}`
- Team-history raw sample: `{"away": "Texas Southern Tigers", "away_score": null, "away_slug": "texas-southern-tigers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Mississippi Valley State Delta Devils", "home_score": null, "home_slug": "mississippi-valley-state-delta-devils", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-11T06:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/mississippi-valley-state-vs-texas-southern/"}`
- Team-history raw sample: `{"away": "Alcorn State Braves", "away_score": null, "away_slug": "alcorn-state-braves", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Texas Southern Tigers", "home_score": null, "home_slug": "texas-southern-tigers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T22:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/texas-southern-vs-alcorn-state/"}`

### Football
- Pending past kickoff: 354
- Accepted finished results: 4
- Settled predictions: 5
- Still pending (all result sources): 406
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 30 attempted; 1 verified; 29 unfinished/invalid; 0 mismatched; 0 failed
- Team-history rows seen: 845
- Team-history parseable finished rows: 1
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 617, "live": 7, "postponed": 34, "upcoming": 187}`
- Team-history raw sample: `{"away": "Queretaro FC", "away_score": null, "away_slug": "queretaro-fc", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Atlante FC", "home_score": null, "home_slug": "atlante-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/queretaro-fc-vs-atlante-fc/y0or5jh94kp9qwz/"}`
- Team-history raw sample: `{"away": "Queretaro FC", "away_score": null, "away_slug": "queretaro-fc", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Puebla", "home_score": null, "home_slug": "puebla", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T03:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/queretaro-fc-vs-puebla/318q66h80p5zqo9/"}`
- Team-history raw sample: `{"away": "Pumas U.N.A.M.", "away_score": null, "away_slug": "pumas-unam", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Queretaro FC", "home_score": null, "home_slug": "queretaro-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-25T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/queretaro-fc-vs-pumas-unam/23xmvkhyojnlqg8/"}`
- Team-history raw sample: `{"away": "Queretaro FC", "away_score": null, "away_slug": "queretaro-fc", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Toluca", "home_score": null, "home_slug": "toluca", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-31T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/queretaro-fc-vs-toluca/y39mp1hd5n2xmoj/"}`
- Team-history raw sample: `{"away": "FC Juarez", "away_score": null, "away_slug": "fc-juarez", "competition": "Mexico Liga MX", "competition_slug": "mexico-liga-mx", "home": "Queretaro FC", "home_score": null, "home_slug": "queretaro-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-08T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/fc-juarez-vs-queretaro-fc/6ypq3nhk5o2emd7/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 0, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 10, "append_only_ledger_links_redundant_with_inline_id": 7, "eligible_linked_predictions": 8, "event_ids_from_append_only_ledger": 3, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 4, "linked_predictions_outside_provider_history_by_sport": {"basketball": 4}, "matched_event_ids": 0, "not_finished_events": 7, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-30", "provider_raw_records": 7, "result_date_candidates_by_sport": {"basketball": 2, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 3}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 2, "football": 1}, "result_request_errors": [], "result_requests": 3, "settled_predictions": 0, "sidecar_linked_predictions": 3, "status": "HISTORY_WINDOW_LIMITED", "unlinked_pending_predictions": 437, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
