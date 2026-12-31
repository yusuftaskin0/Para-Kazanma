# V8 latest settlement reconciliation

- Generated: 2026-12-31T00:59:40.616125+00:00
- Status: SUCCEEDED_WITH_WARNINGS
- Pending checked: 413
- Newly settled predictions: 19
- Remaining pending: 407
- Verified finished but not yet settled: 6
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 180}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2628
- Market observations: 38746
- Overall Brier Score: 0.19317210447436794
- Overall Log Loss: 0.5607591679853514
- Overall accuracy: 0.7003819749135395
- Last-10 early-warning Brier Score: 0.1953894369448961
- Active calibrators: 36
- Calibrators promoted this checkpoint: 0

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 90
- Accepted finished results: 9
- Settled predictions: 3
- Still pending (all result sources): 99
- Validation errors: 0
- Pre-match recording gate skips: 6
- Detail lookups: 41 attempted; 6 verified; 21 unfinished/invalid; 14 mismatched; 0 failed
- Team-history rows seen: 987
- Team-history parseable finished rows: 3
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 598, "live": 19, "unknown": 39, "upcoming": 329}`
- Team-history raw sample: `{"away": "Milwaukee Panthers", "away_score": "47", "away_slug": "milwaukee-panthers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Detroit Mercy Titans", "home_score": "46", "home_slug": "detroit-mercy-titans", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-31T00:00:00+00:00", "score": null, "status": "live", "url": "/basketball/match/detroit-mercy-university-vs-wisc-milwaukee/"}`
- Team-history raw sample: `{"away": "Green Bay Phoenix", "away_score": null, "away_slug": "green-bay-phoenix", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Detroit Mercy Titans", "home_score": null, "home_slug": "detroit-mercy-titans", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T18:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/detroit-mercy-university-vs-wisconsin-green-bay/"}`
- Team-history raw sample: `{"away": "Detroit Mercy Titans", "away_score": null, "away_slug": "detroit-mercy-titans", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Robert Morris Colonials", "home_score": null, "home_slug": "robert-morris-colonials", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-07T00:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/detroit-mercy-university-vs-robert-morris/"}`
- Team-history raw sample: `{"away": "Detroit Mercy Titans", "away_score": null, "away_slug": "detroit-mercy-titans", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Youngstown State Penguins", "home_score": null, "home_slug": "youngstown-state-penguins", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/youngstown-state-vs-detroit-mercy-university/"}`
- Team-history raw sample: `{"away": "Northern Illinois Huskies", "away_score": null, "away_slug": "northern-illinois-huskies", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Detroit Mercy Titans", "home_score": null, "home_slug": "detroit-mercy-titans", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-15T00:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/detroit-mercy-university-vs-northern-illinois/"}`

### Football
- Pending past kickoff: 323
- Accepted finished results: 7
- Settled predictions: 12
- Still pending (all result sources): 308
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 30 attempted; 0 verified; 12 unfinished/invalid; 18 mismatched; 0 failed
- Team-history rows seen: 872
- Team-history parseable finished rows: 7
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 638, "live": 1, "postponed": 36, "upcoming": 195}`
- Team-history raw sample: `{"away": "Chapelton", "away_score": "1", "away_slug": "chapelton", "competition": "Jamaica Premier League", "competition_slug": "jamaica-premier-league", "home": "Waterhouse FC", "home_score": "4", "home_slug": "waterhouse-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-31T00:00:00+00:00", "score": null, "status": "live", "url": "/football/match/chapelton-vs-waterhouse-fc/ednm9wh59yeeryo/"}`
- Team-history raw sample: `{"away": "Waterhouse FC", "away_score": null, "away_slug": "waterhouse-fc", "competition": "Jamaica Premier League", "competition_slug": "jamaica-premier-league", "home": "Tru-Juice FC", "home_score": null, "home_slug": "tru-juice-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T20:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/tru-juice-fc-vs-waterhouse-fc/l7oqdehj6w1xr51/"}`
- Team-history raw sample: `{"away": "Racing United", "away_score": null, "away_slug": "racing-united", "competition": "Jamaica Premier League", "competition_slug": "jamaica-premier-league", "home": "Waterhouse FC", "home_score": null, "home_slug": "waterhouse-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T23:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/waterhouse-fc-vs-racing-united/3glrw7h412ovqdy/"}`
- Team-history raw sample: `{"away": "Waterhouse FC", "away_score": null, "away_slug": "waterhouse-fc", "competition": "Jamaica Premier League", "competition_slug": "jamaica-premier-league", "home": "Dunbeholden FC", "home_score": null, "home_slug": "dunbeholden-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-17T20:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/waterhouse-fc-vs-dunbeholden-fc/23xmvkhyo1goqg8/"}`
- Team-history raw sample: `{"away": "Waterhouse FC", "away_score": null, "away_slug": "waterhouse-fc", "competition": "Jamaica Premier League", "competition_slug": "jamaica-premier-league", "home": "Cavalier FC", "home_score": null, "home_slug": "cavalier-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-25T22:05:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/waterhouse-fc-vs-cavalier-fc/l5ergphk3x54r8k/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 3, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 9, "append_only_ledger_links_redundant_with_inline_id": 7, "eligible_linked_predictions": 11, "event_ids_from_append_only_ledger": 2, "invalid_score_events": 0, "matched_event_ids": 3, "not_finished_events": 5, "pending_predictions_outside_requested_window": 0, "provider_raw_records": 8, "result_date_candidates_by_sport": {"basketball": 5, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 5, "football": 1}, "result_request_errors": ["basketball 2026-12-26: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-26 HTTP 400. response='{\"isSuccess\":false,\"message\":\"\",\"error\":{\"code\":\"InvalidDate\",\"name\":\"InvalidDate\",\"messag", "basketball 2026-12-27: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-27 HTTP 400. response='{\"isSuccess\":false,\"message\":\"\",\"error\":{\"code\":\"InvalidDate\",\"name\":\"InvalidDate\",\"messag"], "result_requests": 6, "settled_predictions": 4, "sidecar_linked_predictions": 2, "status": "PARTIAL", "unlinked_pending_predictions": 387, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
