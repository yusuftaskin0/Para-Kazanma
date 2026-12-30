# V8 latest settlement reconciliation

- Generated: 2026-12-30T12:58:32.443778+00:00
- Status: SUCCEEDED_WITH_WARNINGS
- Pending checked: 494
- Newly settled predictions: 65
- Remaining pending: 444
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 177}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2398
- Market observations: 35392
- Overall Brier Score: 0.19288272471151624
- Overall Log Loss: 0.5595502299259901
- Overall accuracy: 0.7006103074141049
- Last-10 early-warning Brier Score: 0.20058497456575206
- Active calibrators: 32
- Calibrators promoted this checkpoint: 10

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 141
- Accepted finished results: 26
- Settled predictions: 43
- Still pending (all result sources): 95
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 35 attempted; 25 verified; 6 unfinished/invalid; 4 mismatched; 0 failed
- Team-history rows seen: 986
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 615, "live": 3, "unknown": 42, "upcoming": 325}`
- Team-history raw sample: `{"away": "Slavia Prague ERA NBK", "away_score": null, "competition": "Narodni Basketbalova Liga", "home": "BK Decin", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-30T17:30:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Sluneta Usti nad Labem", "away_score": null, "competition": "Narodni Basketbalova Liga", "home": "Slavia Prague ERA NBK", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T14:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Slavia Prague ERA NBK", "away_score": null, "competition": "Narodni Basketbalova Liga", "home": "Srsni Pisek", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-08T16:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Lokomotiva Plzen", "away_score": null, "competition": "Narodni Basketbalova Liga", "home": "Slavia Prague ERA NBK", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Srsni Pisek", "away_score": "92", "competition": "Narodni Basketbalova Liga", "home": "Slavia Prague ERA NBK", "home_score": "86", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-27T14:00:00+00:00", "score": null, "status": "finished"}`

### Football
- Pending past kickoff: 353
- Accepted finished results: 14
- Settled predictions: 19
- Still pending (all result sources): 349
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 60 attempted; 0 verified; 22 unfinished/invalid; 8 mismatched; 30 failed
- Team-history rows seen: 826
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 608, "live": 11, "postponed": 32, "upcoming": 175}`
- Team-history raw sample: `{"away": "Tabora United FC", "away_score": null, "competition": "Tanzanian Premier League", "home": "Dodoma Jiji FC", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T16:00:00+00:00", "score": null, "status": "postponed"}`
- Team-history raw sample: `{"away": "Dodoma Jiji FC", "away_score": null, "competition": "Tanzanian Premier League", "home": "JKT Tanzania", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-15T15:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Mbeya City", "away_score": null, "competition": "Tanzanian Premier League", "home": "Dodoma Jiji FC", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-22T16:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Azam", "away_score": null, "competition": "Tanzanian Premier League", "home": "Dodoma Jiji FC", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-04T17:30:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Pamba Jiji", "away_score": null, "competition": "Tanzanian Premier League", "home": "Dodoma Jiji FC", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-07T18:00:00+00:00", "score": null, "status": "upcoming"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 3, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 12, "append_only_ledger_links_redundant_with_inline_id": 7, "eligible_linked_predictions": 14, "event_ids_from_append_only_ledger": 5, "invalid_score_events": 0, "matched_event_ids": 3, "not_finished_events": 7, "pending_predictions_outside_requested_window": 0, "provider_raw_records": 10, "result_date_candidates_by_sport": {"basketball": 4, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 4, "football": 1}, "result_request_errors": ["basketball 2026-12-26: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-26 HTTP 400."], "result_requests": 5, "settled_predictions": 3, "sidecar_linked_predictions": 5, "status": "PARTIAL", "unlinked_pending_predictions": 418, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
