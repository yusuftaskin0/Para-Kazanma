# V8 latest settlement reconciliation

- Generated: 2026-12-29T21:14:47.289653+00:00
- Status: SUCCEEDED_WITH_WARNINGS
- Pending checked: 456
- Newly settled predictions: 5
- Remaining pending: 451
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 172}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2161
- Market observations: 31828
- Overall Brier Score: 0.19126285044065858
- Overall Log Loss: 0.5548485664712978
- Overall accuracy: 0.7018348623853211
- Last-10 early-warning Brier Score: 0.22585930608791946
- Active calibrators: 26
- Calibrators promoted this checkpoint: 1

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 74
- Accepted finished results: 2
- Settled predictions: 2
- Still pending (all result sources): 71
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 47 attempted; 0 verified; 24 unfinished/invalid; 23 mismatched; 0 failed
- Team-history rows seen: 878
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 550, "live": 1, "unknown": 46, "upcoming": 279}`
- Team-history raw sample: `{"away": "BC Roma SPQR", "away_score": null, "competition": "Lega Basket Serie A", "home": "Pallacanestro Reggiana", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T19:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "BC Roma SPQR", "away_score": null, "competition": "Lega Basket Serie A", "home": "Pallacanestro Reggiana", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T19:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Pallacanestro Reggiana", "away_score": null, "competition": "Lega Basket Serie A", "home": "Snaidero Cucine Udine", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T19:30:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Pallacanestro Reggiana", "away_score": null, "competition": "Lega Basket Serie A", "home": "Snaidero Cucine Udine", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T19:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Benetton Treviso", "away_score": null, "competition": "Lega Basket Serie A", "home": "Pallacanestro Reggiana", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T19:00:00+00:00", "score": null, "status": "upcoming"}`

### Football
- Pending past kickoff: 382
- Accepted finished results: 1
- Settled predictions: 2
- Still pending (all result sources): 380
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 59 attempted; 1 verified; 22 unfinished/invalid; 7 mismatched; 29 failed
- Team-history rows seen: 895
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 620, "live": 16, "postponed": 35, "upcoming": 224}`
- Team-history raw sample: `{"away": "Leicester City", "away_score": "0", "competition": "English Football League One", "home": "Leyton Orient", "home_score": "1", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-29T19:45:00+00:00", "score": null, "status": "live"}`
- Team-history raw sample: `{"away": "Oxford United", "away_score": null, "competition": "English Football League One", "home": "Leyton Orient", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-01T15:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Chesterfield", "away_score": null, "competition": "FA Cup", "home": "Leyton Orient", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T15:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Leyton Orient", "away_score": null, "competition": "English Football League One", "home": "Notts County", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T15:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Leyton Orient", "away_score": null, "competition": "English Football League One", "home": "Blackpool", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T15:00:00+00:00", "score": null, "status": "upcoming"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 1, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 35, "append_only_ledger_links_redundant_with_inline_id": 17, "eligible_linked_predictions": 37, "event_ids_from_append_only_ledger": 18, "invalid_score_events": 0, "matched_event_ids": 1, "not_finished_events": 3, "pending_predictions_outside_requested_window": 0, "provider_raw_records": 4, "result_date_candidates_by_sport": {"basketball": 4, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 4, "football": 1}, "result_request_errors": ["basketball 2026-12-26: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-26 HTTP 400."], "result_requests": 5, "settled_predictions": 1, "sidecar_linked_predictions": 18, "status": "PARTIAL", "unlinked_pending_predictions": 415, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
