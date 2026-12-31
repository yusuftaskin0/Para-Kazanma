# V8 latest settlement reconciliation

- Generated: 2026-12-31T12:57:29.697162+00:00
- Status: SUCCEEDED
- Pending checked: 351
- Newly settled predictions: 8
- Remaining pending: 356
- Verified finished but not yet settled: 6
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 320}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2740
- Market observations: 40430
- Overall Brier Score: 0.19450041446232466
- Overall Log Loss: 0.5641364948891842
- Overall accuracy: 0.6976007914914667
- Last-10 early-warning Brier Score: 0.2186014681183441
- Active calibrators: 38
- Calibrators promoted this checkpoint: 2

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 63
- Accepted finished results: 6
- Settled predictions: 0
- Still pending (all result sources): 63
- Validation errors: 0
- Pre-match recording gate skips: 6
- Detail lookups: 42 attempted; 6 verified; 20 unfinished/invalid; 16 mismatched; 0 failed
- Team-history rows seen: 681
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 421, "live": 1, "unknown": 44, "upcoming": 213}`
- Team-history raw sample: `{"away": "Manchester Basketball", "away_score": null, "away_slug": "manchester-basketball", "competition": "British Super League Basketball", "competition_slug": "british-super-league-basketball", "home": "Sheffield Sharks", "home_score": null, "home_slug": "sheffield-sharks", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-31T16:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/manchester-basketball-vs-sheffield-sharks/"}`
- Team-history raw sample: `{"away": "Sheffield Sharks", "away_score": null, "away_slug": "sheffield-sharks", "competition": "British Super League Basketball", "competition_slug": "british-super-league-basketball", "home": "London Lions", "home_score": null, "home_slug": "london-lions", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T18:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/london-lions-vs-sheffield-sharks/"}`
- Team-history raw sample: `{"away": "Leicester Riders", "away_score": null, "away_slug": "leicester-riders", "competition": "British Basketball League Cup", "competition_slug": "british-basketball-league-cup", "home": "Sheffield Sharks", "home_score": null, "home_slug": "sheffield-sharks", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T16:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/leicester-riders-vs-sheffield-sharks/"}`
- Team-history raw sample: `{"away": "Bristol Academy Flyers", "away_score": null, "away_slug": "bristol-academy-flyers", "competition": "British Super League Basketball", "competition_slug": "british-super-league-basketball", "home": "Sheffield Sharks", "home_score": null, "home_slug": "sheffield-sharks", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T19:30:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/sheffield-sharks-vs-bristol-academy-flyers/"}`
- Team-history raw sample: `{"away": "Sheffield Sharks", "away_score": null, "away_slug": "sheffield-sharks", "competition": "British Super League Basketball", "competition_slug": "british-super-league-basketball", "home": "Caledonia Gladiators", "home_score": null, "home_slug": "caledonia-gladiators", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-22T19:30:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/sheffield-sharks-vs-caledonia-gladiators/"}`

### Football
- Pending past kickoff: 288
- Accepted finished results: 4
- Settled predictions: 7
- Still pending (all result sources): 293
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 30 attempted; 0 verified; 10 unfinished/invalid; 20 mismatched; 0 failed
- Team-history rows seen: 848
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 630, "live": 4, "postponed": 37, "upcoming": 176}`
- Team-history raw sample: `{"away": "TP Ho Chi Minh  U21", "away_score": "2", "away_slug": "tp-ho-chi-minh-u21", "competition": "Vietnam U21 Championship", "competition_slug": "vietnam-u21-championship", "home": "T T Hanoi U21", "home_score": "4", "home_slug": "t-t-hanoi-u21", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-07-16T11:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/t-t-hanoi-u21-vs-tp-ho-chi-minh-u21/4jwq2ghnyww1m0v/"}`
- Team-history raw sample: `{"away": "PVF CAND U21", "away_score": "2", "away_slug": "pvf-cand-u21", "competition": "Vietnam U21 Championship", "competition_slug": "vietnam-u21-championship", "home": "TP Ho Chi Minh  U21", "home_score": "1", "home_slug": "tp-ho-chi-minh-u21", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-07-14T11:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/pvf-cand-u21-vs-tp-ho-chi-minh-u21/x7lm7phjyvvgm2w/"}`
- Team-history raw sample: `{"away": "TP Ho Chi Minh  U21", "away_score": "2", "away_slug": "tp-ho-chi-minh-u21", "competition": "Vietnam U21 Championship", "competition_slug": "vietnam-u21-championship", "home": "Hung Vuong An Giang U21", "home_score": "0", "home_slug": "hung-vuong-an-giang-u21", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-07-12T11:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/tp-ho-chi-minh-u21-vs-hung-vuong-an-giang-u21/jw2r09hky333rz8/"}`
- Team-history raw sample: `{"away": "SHB Da Nang U21", "away_score": "1", "away_slug": "shb-da-nang-u21", "competition": "Vietnam U21 Championship", "competition_slug": "vietnam-u21-championship", "home": "TP Ho Chi Minh  U21", "home_score": "0", "home_slug": "tp-ho-chi-minh-u21", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-07-05T08:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/shb-da-nang-u21-vs-tp-ho-chi-minh-u21/dn1m1ghlz8yomoe/"}`
- Team-history raw sample: `{"away": "TP Ho Chi Minh  U21", "away_score": "4", "away_slug": "tp-ho-chi-minh-u21", "competition": "Vietnam U21 Championship", "competition_slug": "vietnam-u21-championship", "home": "Hoang Anh Gia Lai U21", "home_score": "0", "home_slug": "hoang-anh-gia-lai-u21", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-07-03T08:30:00+00:00", "score": null, "status": "finished", "url": "/football/match/tp-ho-chi-minh-u21-vs-hoang-anh-gia-lai-u21/965mkyhkxnd3r1g/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 1, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 6, "append_only_ledger_links_redundant_with_inline_id": 6, "eligible_linked_predictions": 6, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 2, "linked_predictions_outside_provider_history_by_sport": {"basketball": 2}, "matched_event_ids": 1, "not_finished_events": 5, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-28", "provider_raw_records": 6, "result_date_candidates_by_sport": {"basketball": 3}, "result_dates_deferred_by_sport": {"basketball": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 2}, "result_dates_rotation_offset_by_sport": {"basketball": 0}, "result_dates_selected_by_sport": {"basketball": 3}, "result_request_errors": [], "result_requests": 3, "settled_predictions": 1, "sidecar_linked_predictions": 0, "status": "PARTIAL_HISTORY_WINDOW", "unlinked_pending_predictions": 336, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
