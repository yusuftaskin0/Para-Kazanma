# V8 latest settlement reconciliation

- Generated: 2027-01-01T07:18:31.177175+00:00
- Status: SUCCEEDED
- Pending checked: 367
- Newly settled predictions: 22
- Remaining pending: 345
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 329}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2918
- Market observations: 43080
- Overall Brier Score: 0.19594211076327378
- Overall Log Loss: 0.5678817595687737
- Overall accuracy: 0.6947771587743733
- Last-10 early-warning Brier Score: 0.26442690076296765
- Active calibrators: 39
- Calibrators promoted this checkpoint: 0

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 81
- Accepted finished results: 21
- Settled predictions: 21
- Still pending (all result sources): 60
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 35 attempted; 21 verified; 12 unfinished/invalid; 2 mismatched; 0 failed
- Team-history rows seen: 835
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 522, "unknown": 43, "upcoming": 268}`
- Team-history raw sample: `{"away": "Basketbol Brno", "away_score": null, "away_slug": "basketbol-brno", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "BK Olomoucko", "home_score": null, "home_slug": "bk-olomoucko", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T16:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/bk-olomoucko-vs-basketbol-brno/"}`
- Team-history raw sample: `{"away": "BK Olomoucko", "away_score": null, "away_slug": "bk-olomoucko", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Srsni Pisek", "home_score": null, "home_slug": "srsni-pisek", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T17:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/bk-olomoucko-vs-srsni-pisek/"}`
- Team-history raw sample: `{"away": "BK Olomoucko", "away_score": "61", "away_slug": "bk-olomoucko", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "BK Opava", "home_score": "88", "home_slug": "bk-opava", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-30T17:00:00+00:00", "score": null, "status": "finished", "url": "/basketball/match/bk-olomoucko-vs-bk-opava/"}`
- Team-history raw sample: `{"away": "USK Prague", "away_score": "87", "away_slug": "usk-prague", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "BK Olomoucko", "home_score": "74", "home_slug": "bk-olomoucko", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-27T16:00:00+00:00", "score": null, "status": "finished", "url": "/basketball/match/bk-olomoucko-vs-usk-prague/"}`
- Team-history raw sample: `{"away": "BK Olomoucko", "away_score": "66", "away_slug": "bk-olomoucko", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Lokomotiva Plzen", "home_score": "82", "home_slug": "lokomotiva-plzen", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-22T16:00:00+00:00", "score": null, "status": "finished", "url": "/basketball/match/lokomotiva-plzen-vs-bk-olomoucko/"}`

### Football
- Pending past kickoff: 286
- Accepted finished results: 0
- Settled predictions: 0
- Still pending (all result sources): 285
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 30 attempted; 0 verified; 13 unfinished/invalid; 17 mismatched; 0 failed
- Team-history rows seen: 876
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 643, "live": 1, "postponed": 29, "upcoming": 202}`
- Team-history raw sample: `{"away": "YIbin Team", "away_score": "0", "away_slug": "yibin-team", "competition": "Sichuan City Football League", "competition_slug": "sichuan-city-football-league", "home": "Aba Prefecture Team", "home_score": "0", "home_slug": "aba-prefecture-team", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-01T06:30:00+00:00", "score": null, "status": "live", "url": "/football/match/aba-prefecture-team-vs-yibin-team/l7oqdehjnp3gr51/"}`
- Team-history raw sample: `{"away": "Aba Prefecture Team", "away_score": null, "away_slug": "aba-prefecture-team", "competition": "Sichuan City Football League", "competition_slug": "sichuan-city-football-league", "home": "Suining Team", "home_score": null, "home_slug": "suining-team", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T11:35:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/aba-prefecture-team-vs-suining-team/2y8m4zhv3ow7ql0/"}`
- Team-history raw sample: `{"away": "Aba Prefecture Team", "away_score": null, "away_slug": "aba-prefecture-team", "competition": "Sichuan City Football League", "competition_slug": "sichuan-city-football-league", "home": "Guangyuan Team", "home_score": null, "home_slug": "guangyuan-team", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-20T11:35:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/guangyuan-team-vs-aba-prefecture-team/4wyrn4hy83xlq86/"}`
- Team-history raw sample: `{"away": "Yaan Team", "away_score": null, "away_slug": "yaan-team", "competition": "Sichuan City Football League", "competition_slug": "sichuan-city-football-league", "home": "Aba Prefecture Team", "home_score": null, "home_slug": "aba-prefecture-team", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-27T06:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/yaan-team-vs-aba-prefecture-team/3glrw7h4w872qdy/"}`
- Team-history raw sample: `{"away": "Aba Prefecture Team", "away_score": null, "away_slug": "aba-prefecture-team", "competition": "Sichuan City Football League", "competition_slug": "sichuan-city-football-league", "home": "Liangshan Team", "home_score": null, "home_slug": "liangshan-team", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-03-27T11:35:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/liangshan-team-vs-aba-prefecture-team/ednm9wh5knwvryo/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 1, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 5, "append_only_ledger_links_redundant_with_inline_id": 4, "eligible_linked_predictions": 3, "event_ids_from_append_only_ledger": 1, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 4, "linked_predictions_outside_provider_history_by_sport": {"basketball": 4}, "matched_event_ids": 1, "not_finished_events": 2, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-29", "provider_raw_records": 3, "result_date_candidates_by_sport": {"basketball": 2, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 3}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 2, "football": 1}, "result_request_errors": [], "result_requests": 3, "settled_predictions": 1, "sidecar_linked_predictions": 1, "status": "PARTIAL_HISTORY_WINDOW", "unlinked_pending_predictions": 339, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
