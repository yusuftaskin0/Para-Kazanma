# V8 latest settlement reconciliation

- Generated: 2026-12-30T18:55:07.698456+00:00
- Status: SUCCEEDED_WITH_WARNINGS
- Pending checked: 517
- Newly settled predictions: 78
- Remaining pending: 448
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 177}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2476
- Market observations: 36498
- Overall Brier Score: 0.1937489296478462
- Overall Log Loss: 0.5618553907154626
- Overall accuracy: 0.6985862239026795
- Last-10 early-warning Brier Score: 0.18153037027530156
- Active calibrators: 32
- Calibrators promoted this checkpoint: 6

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 112
- Accepted finished results: 5
- Settled predictions: 6
- Still pending (all result sources): 111
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 43 attempted; 2 verified; 27 unfinished/invalid; 14 mismatched; 0 failed
- Team-history rows seen: 990
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 616, "live": 2, "unknown": 38, "upcoming": 332}`
- Team-history raw sample: `{"away": "Evansville Purple Aces", "away_score": null, "competition": "National Collegiate Athletic Association", "home": "Northern Iowa Panthers", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T21:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Indiana State Sycamores", "away_score": null, "competition": "National Collegiate Athletic Association", "home": "Evansville Purple Aces", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-05T06:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Evansville Purple Aces", "away_score": null, "competition": "National Collegiate Athletic Association", "home": "Murray State Racers", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T06:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Belmont Bruins", "away_score": null, "competition": "National Collegiate Athletic Association", "home": "Evansville Purple Aces", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-12T06:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "UIC Flames", "away_score": null, "competition": "National Collegiate Athletic Association", "home": "Evansville Purple Aces", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T21:00:00+00:00", "score": null, "status": "upcoming"}`

### Football
- Pending past kickoff: 405
- Accepted finished results: 42
- Settled predictions: 70
- Still pending (all result sources): 337
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 59 attempted; 1 verified; 16 unfinished/invalid; 13 mismatched; 29 failed
- Team-history rows seen: 837
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 617, "live": 4, "postponed": 24, "upcoming": 191}`
- Team-history raw sample: `{"away": "Buriram United", "away_score": null, "competition": "Thai League 1", "home": "Chiangrai United", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-31T12:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Chiangrai United", "away_score": null, "competition": "Thai League 1", "home": "Sisaket United", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-12T12:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "PT Prachuap FC", "away_score": null, "competition": "Thai League 1", "home": "Chiangrai United", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-20T11:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Chiangrai United", "away_score": null, "competition": "Thai League 1", "home": "Ratchaburi FC", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-27T12:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "BG Pathum United", "away_score": null, "competition": "Thai League 1", "home": "Chiangrai United", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-03-06T11:30:00+00:00", "score": null, "status": "upcoming"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 2, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 9, "append_only_ledger_links_redundant_with_inline_id": 9, "eligible_linked_predictions": 11, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "matched_event_ids": 2, "not_finished_events": 8, "pending_predictions_outside_requested_window": 0, "provider_raw_records": 10, "result_date_candidates_by_sport": {"basketball": 4, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 4, "football": 1}, "result_request_errors": ["basketball 2026-12-26: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-26 HTTP 400."], "result_requests": 5, "settled_predictions": 2, "sidecar_linked_predictions": 0, "status": "PARTIAL", "unlinked_pending_predictions": 430, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
