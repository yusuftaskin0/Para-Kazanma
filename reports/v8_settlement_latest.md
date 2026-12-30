# V8 latest settlement reconciliation

- Generated: 2026-12-30T07:11:51.669881+00:00
- Status: SUCCEEDED_WITH_WARNINGS
- Pending checked: 448
- Newly settled predictions: 25
- Remaining pending: 423
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 177}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2333
- Market observations: 34390
- Overall Brier Score: 0.19296905015884078
- Overall Log Loss: 0.5594986775873747
- Overall accuracy: 0.7001744693224775
- Last-10 early-warning Brier Score: 0.20434868991169183
- Active calibrators: 27
- Calibrators promoted this checkpoint: 2

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 137
- Accepted finished results: 3
- Settled predictions: 3
- Still pending (all result sources): 132
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 58 attempted; 3 verified; 54 unfinished/invalid; 1 mismatched; 0 failed
- Team-history rows seen: 990
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 629, "unknown": 34, "upcoming": 327}`
- Team-history raw sample: `{"away": "Podgorica", "away_score": null, "competition": "Adriatic Basketball D2", "home": "Sencur KK", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-06T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Nova Gorica Mladi", "away_score": null, "competition": "Liga Nova KBM", "home": "Sencur KK", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Sencur KK", "away_score": null, "competition": "Adriatic Basketball D2", "home": "KK TFT Skopje", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-12T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Sencur KK", "away_score": null, "competition": "Adriatic Basketball D2", "home": "KK TFT Skopje", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-12T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Sencur KK", "away_score": null, "competition": "Liga Nova KBM", "home": "Ilirija", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-13T17:00:00+00:00", "score": null, "status": "upcoming"}`

### Football
- Pending past kickoff: 311
- Accepted finished results: 10
- Settled predictions: 20
- Still pending (all result sources): 291
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 51 attempted; 0 verified; 9 unfinished/invalid; 21 mismatched; 21 failed
- Team-history rows seen: 802
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 605, "live": 2, "postponed": 39, "upcoming": 155}`
- Team-history raw sample: `{"away": "AS Binah", "away_score": null, "competition": "Togolese Premier Division", "home": "Etoile Filante de Lomé", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T15:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Entente 2", "away_score": null, "competition": "Togolese Premier Division", "home": "AS Binah", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T16:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "AS Binah", "away_score": null, "competition": "Togolese Premier Division", "home": "Tambo FC", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-17T16:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Gomido FC", "away_score": null, "competition": "Togolese Premier Division", "home": "AS Binah", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-31T16:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "AS Binah", "away_score": null, "competition": "Togolese Premier Division", "home": "Unisport de Sokode", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-07T16:00:00+00:00", "score": null, "status": "upcoming"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 2, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 5, "append_only_ledger_links_redundant_with_inline_id": 5, "eligible_linked_predictions": 7, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "matched_event_ids": 2, "not_finished_events": 4, "pending_predictions_outside_requested_window": 0, "provider_raw_records": 6, "result_date_candidates_by_sport": {"basketball": 4}, "result_dates_deferred_by_sport": {"basketball": 0}, "result_dates_rotation_offset_by_sport": {"basketball": 0}, "result_dates_selected_by_sport": {"basketball": 4}, "result_request_errors": ["basketball 2026-12-26: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-26 HTTP 400."], "result_requests": 4, "settled_predictions": 2, "sidecar_linked_predictions": 0, "status": "PARTIAL", "unlinked_pending_predictions": 418, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
