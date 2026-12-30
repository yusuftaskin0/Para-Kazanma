# V8 latest settlement reconciliation

- Generated: 2026-12-30T01:02:46.840704+00:00
- Status: SUCCEEDED_WITH_WARNINGS
- Pending checked: 547
- Newly settled predictions: 75
- Remaining pending: 472
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 172}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2236
- Market observations: 32888
- Overall Brier Score: 0.19285485313634848
- Overall Log Loss: 0.5588587778460294
- Overall accuracy: 0.6993432254925809
- Last-10 early-warning Brier Score: 0.25753016010593555
- Active calibrators: 27
- Calibrators promoted this checkpoint: 1

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 166
- Accepted finished results: 1
- Settled predictions: 2
- Still pending (all result sources): 161
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 60 attempted; 0 verified; 58 unfinished/invalid; 2 mismatched; 0 failed
- Team-history rows seen: 993
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 617, "live": 22, "unknown": 23, "upcoming": 331}`
- Team-history raw sample: `{"away": "Basketbol Brno", "away_score": null, "competition": "Narodni Basketbalova Liga", "home": "Srsni Pisek", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-30T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Srsni Pisek", "away_score": null, "competition": "Narodni Basketbalova Liga", "home": "BK Decin", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Slavia Prague ERA NBK", "away_score": null, "competition": "Narodni Basketbalova Liga", "home": "Srsni Pisek", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-08T16:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "BK Olomoucko", "away_score": null, "competition": "Narodni Basketbalova Liga", "home": "Srsni Pisek", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "Srsni Pisek", "away_score": "92", "competition": "Narodni Basketbalova Liga", "home": "Slavia Prague ERA NBK", "home_score": "86", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-27T14:00:00+00:00", "score": null, "status": "finished"}`

### Football
- Pending past kickoff: 381
- Accepted finished results: 30
- Settled predictions: 59
- Still pending (all result sources): 311
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 30 attempted; 0 verified; 7 unfinished/invalid; 23 mismatched; 0 failed
- Team-history rows seen: 856
- Team-history parseable finished rows: 8
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 630, "live": 1, "postponed": 40, "upcoming": 185}`
- Team-history raw sample: `{"away": "Jeunesse Sportive Massira", "away_score": null, "competition": "Morocco Botola 2", "home": "Ittihad Zemmouri Khemisset", "home_score": null, "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T17:00:00+00:00", "score": null, "status": "upcoming"}`
- Team-history raw sample: `{"away": "SCCM Chabab Mohamedia", "away_score": "0", "competition": "Morocco Botola 2", "home": "Jeunesse Sportive Massira", "home_score": "3", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-27T15:00:00+00:00", "score": null, "status": "finished"}`
- Team-history raw sample: `{"away": "Jeunesse Sportive Massira", "away_score": "0", "competition": "Morocco Botola 2", "home": "Chabab Atlas Khenifra", "home_score": "0", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-19T14:30:00+00:00", "score": null, "status": "finished"}`
- Team-history raw sample: `{"away": "Olympique de Safi", "away_score": "0", "competition": "Morocco Botola 2", "home": "Jeunesse Sportive Massira", "home_score": "0", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-12T14:30:00+00:00", "score": null, "status": "finished"}`
- Team-history raw sample: `{"away": "Jeunesse Sportive Massira", "away_score": "1", "competition": "Morocco Botola 2", "home": "OCK Olympique de Khouribga", "home_score": "2", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-06T15:00:00+00:00", "score": null, "status": "finished"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 14, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 22, "append_only_ledger_links_redundant_with_inline_id": 22, "eligible_linked_predictions": 24, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "matched_event_ids": 14, "not_finished_events": 8, "pending_predictions_outside_requested_window": 0, "provider_raw_records": 22, "result_date_candidates_by_sport": {"basketball": 5, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 5, "football": 1}, "result_request_errors": ["basketball 2026-12-26: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-26 HTTP 400."], "result_requests": 6, "settled_predictions": 14, "sidecar_linked_predictions": 0, "status": "PARTIAL", "unlinked_pending_predictions": 462, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
