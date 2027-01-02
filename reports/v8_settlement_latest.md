# V8 latest settlement reconciliation

- Generated: 2027-01-02T07:06:34.535944+00:00
- Status: SUCCEEDED
- Pending checked: 394
- Newly settled predictions: 3
- Remaining pending: 391
- Verified finished but not yet settled: 3
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 342}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 3150
- Market observations: 46412
- Overall Brier Score: 0.19681615472023575
- Overall Log Loss: 0.570515996261047
- Overall accuracy: 0.6941954666896493
- Last-10 early-warning Brier Score: 0.20002897840277406
- Active calibrators: 41
- Calibrators promoted this checkpoint: 0

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 94
- Accepted finished results: 3
- Settled predictions: 0
- Still pending (all result sources): 92
- Validation errors: 0
- Pre-match recording gate skips: 3
- Detail lookups: 32 attempted; 0 verified; 30 unfinished/invalid; 2 mismatched; 0 failed
- Team-history rows seen: 992
- Team-history parseable finished rows: 3
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 616, "unknown": 40, "upcoming": 335}`
- Team-history raw sample: `{"away": "Southern Jaguars", "away_score": null, "away_slug": "southern-jaguars", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Texas Southern Tigers", "home_score": null, "home_slug": "texas-southern-tigers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T22:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/southern-vs-texas-southern-1/"}`
- Team-history raw sample: `{"away": "Grambling Tigers", "away_score": null, "away_slug": "grambling-tigers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Texas Southern Tigers", "home_score": null, "home_slug": "texas-southern-tigers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-05T01:30:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/texas-southern-vs-grambling/"}`
- Team-history raw sample: `{"away": "Texas Southern Tigers", "away_score": null, "away_slug": "texas-southern-tigers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Arkansas-Pine Bluff Golden Lions", "home_score": null, "home_slug": "arkansas-pine-bluff-golden-lions", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T06:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/university-of-arkansas-at-pine-bluff-vs-texas-southern/"}`
- Team-history raw sample: `{"away": "Texas Southern Tigers", "away_score": null, "away_slug": "texas-southern-tigers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Mississippi Valley State Delta Devils", "home_score": null, "home_slug": "mississippi-valley-state-delta-devils", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-11T06:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/mississippi-valley-state-vs-texas-southern/"}`
- Team-history raw sample: `{"away": "Alcorn State Braves", "away_score": null, "away_slug": "alcorn-state-braves", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Texas Southern Tigers", "home_score": null, "home_slug": "texas-southern-tigers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T22:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/texas-southern-vs-alcorn-state/"}`

### Football
- Pending past kickoff: 300
- Accepted finished results: 1
- Settled predictions: 1
- Still pending (all result sources): 299
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 60 attempted; 0 verified; 20 unfinished/invalid; 40 mismatched; 0 failed
- Team-history rows seen: 885
- Team-history parseable finished rows: 1
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 633, "live": 3, "postponed": 36, "upcoming": 212}`
- Team-history raw sample: `{"away": "Melbourne Victory Women", "away_score": "0", "away_slug": "melbourne-victory-women", "competition": "Australia W-League", "competition_slug": "australia-w-league", "home": "Canberra United Women", "home_score": "2", "home_slug": "canberra-united-women", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T06:00:00+00:00", "score": null, "status": "live", "url": "/football/match/canberra-united-women-vs-melbourne-victory-women/jw2r09hke5vwrz8/"}`
- Team-history raw sample: `{"away": "Canberra United Women", "away_score": null, "away_slug": "canberra-united-women", "competition": "Australia W-League", "competition_slug": "australia-w-league", "home": "Adelaide United Women", "home_score": null, "home_slug": "adelaide-united-women", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T05:50:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/canberra-united-women-vs-adelaide-united-women/2y8m4zh52v9nql0/"}`
- Team-history raw sample: `{"away": "Canberra United Women", "away_score": null, "away_slug": "canberra-united-women", "competition": "Australia W-League", "competition_slug": "australia-w-league", "home": "Melbourne City Women", "home_score": null, "home_slug": "melbourne-city-women", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T08:45:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/canberra-united-women-vs-melbourne-city-women/y0or5jh8v9k5qwz/"}`
- Team-history raw sample: `{"away": "Central Coast Mariners Women", "away_score": null, "away_slug": "central-coast-mariners-women", "competition": "Australia W-League", "competition_slug": "australia-w-league", "home": "Canberra United Women", "home_score": null, "home_slug": "canberra-united-women", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-31T06:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/canberra-united-women-vs-central-coast-mariners-women-2/dn1m1ghl59yemoe/"}`
- Team-history raw sample: `{"away": "Canberra United Women", "away_score": null, "away_slug": "canberra-united-women", "competition": "Australia W-League", "competition_slug": "australia-w-league", "home": "Brisbane Roar Women", "home_score": null, "home_slug": "brisbane-roar-women", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-06T07:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/canberra-united-women-vs-brisbane-roar-women/jw2r09hke5ywrz8/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 2, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 5, "append_only_ledger_links_redundant_with_inline_id": 5, "eligible_linked_predictions": 3, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 4, "linked_predictions_outside_provider_history_by_sport": {"basketball": 4}, "matched_event_ids": 2, "not_finished_events": 1, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-30", "provider_raw_records": 3, "result_date_candidates_by_sport": {"basketball": 2}, "result_dates_deferred_by_sport": {"basketball": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 3}, "result_dates_rotation_offset_by_sport": {"basketball": 0}, "result_dates_selected_by_sport": {"basketball": 2}, "result_request_errors": [], "result_requests": 2, "settled_predictions": 2, "sidecar_linked_predictions": 0, "status": "PARTIAL_HISTORY_WINDOW", "unlinked_pending_predictions": 386, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
