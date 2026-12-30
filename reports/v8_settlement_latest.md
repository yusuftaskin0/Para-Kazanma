# V8 latest settlement reconciliation

- Generated: 2026-12-30T20:08:45.810070+00:00
- Status: SUCCEEDED_WITH_WARNINGS
- Pending checked: 481
- Newly settled predictions: 17
- Remaining pending: 473
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 177}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2509
- Market observations: 37008
- Overall Brier Score: 0.19390386691084485
- Overall Log Loss: 0.5622452966263769
- Overall accuracy: 0.6979842196281885
- Last-10 early-warning Brier Score: 0.18407529841764253
- Active calibrators: 33
- Calibrators promoted this checkpoint: 5

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 107
- Accepted finished results: 8
- Settled predictions: 16
- Still pending (all result sources): 90
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 52 attempted; 8 verified; 16 unfinished/invalid; 28 mismatched; 0 failed
- Team-history rows seen: 980
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 609, "live": 1, "unknown": 50, "upcoming": 318}`
- Team-history raw sample: `{"away": "Snaidero Cucine Udine", "away_score": null, "competition": "Lega Basket Serie A", "home": "Reyer Venezia", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Snaidero Cucine Udine", "away_score": null, "competition": "Lega Basket Serie A", "home": "Reyer Venezia", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T19:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Reyer Venezia", "away_score": null, "competition": "EuroCup Basketball", "home": "Siauliai", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-06T16:30:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Reyer Venezia", "away_score": null, "competition": "Lega Basket Serie A", "home": "Aquila Basket Trento", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T19:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Reyer Venezia", "away_score": null, "competition": "Lega Basket Serie A", "home": "Aquila Basket Trento", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T19:00:00+00:00", "score": null, "status": "upcoming"}`

### Football
- Pending past kickoff: 374
- Accepted finished results: 0
- Settled predictions: 0
- Still pending (all result sources): 383
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 38 attempted; 0 verified; 20 unfinished/invalid; 10 mismatched; 8 failed
- Team-history rows seen: 870
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 625, "live": 7, "postponed": 39, "upcoming": 199}`
- Team-history raw sample: `{"away": "Falkirk", "away_score": "0", "competition": "Scottish Premiership", "home": "Kilmarnock F.C.", "home_score": "1", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-30T19:45:00+00:00", "score": null, "status": "live"}`
- Team-history raw sample: `{"away": "Kilmarnock F.C.", "away_score": null, "competition": "Scottish Premiership", "home": "Heart of Midlothian F.C.", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T15:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "St Mirren F.C.", "away_score": null, "competition": "Scottish Premiership", "home": "Kilmarnock F.C.", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T15:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Queen's Park", "away_score": null, "competition": "Scottish Cup", "home": "Kilmarnock F.C.", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T15:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Kilmarnock F.C.", "away_score": null, "competition": "Scottish Premiership", "home": "Hibernian F.C.", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-23T15:00:00+00:00", "score": null, "status": "upcoming"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 1, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 21, "append_only_ledger_links_redundant_with_inline_id": 13, "eligible_linked_predictions": 23, "event_ids_from_append_only_ledger": 8, "invalid_score_events": 0, "matched_event_ids": 1, "not_finished_events": 17, "pending_predictions_outside_requested_window": 0, "provider_raw_records": 18, "result_date_candidates_by_sport": {"basketball": 4, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 4, "football": 1}, "result_request_errors": ["basketball 2026-12-26: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-26 HTTP 400."], "result_requests": 5, "settled_predictions": 1, "sidecar_linked_predictions": 8, "status": "PARTIAL", "unlinked_pending_predictions": 442, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
