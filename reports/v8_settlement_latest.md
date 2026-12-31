# V8 latest settlement reconciliation

- Generated: 2026-12-31T07:18:29.376554+00:00
- Status: SUCCEEDED_WITH_WARNINGS
- Pending checked: 358
- Newly settled predictions: 6
- Remaining pending: 352
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 272}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2701
- Market observations: 39842
- Overall Brier Score: 0.19408790859753733
- Overall Log Loss: 0.5631022416349893
- Overall accuracy: 0.6984589127051855
- Last-10 early-warning Brier Score: 0.19095623231525716
- Active calibrators: 36
- Calibrators promoted this checkpoint: 0

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 80
- Accepted finished results: 6
- Settled predictions: 6
- Still pending (all result sources): 74
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 55 attempted; 5 verified; 48 unfinished/invalid; 2 mismatched; 0 failed
- Team-history rows seen: 1003
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 624, "unknown": 38, "upcoming": 339}`
- Team-history raw sample: `{"away": "Valley Suns", "away_score": null, "away_slug": "valley-suns", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Texas Legends", "home_score": null, "home_slug": "texas-legends", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/valley-suns-vs-texas-legends/"}`
- Team-history raw sample: `{"away": "Texas Legends", "away_score": null, "away_slug": "texas-legends", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Valley Suns", "home_score": null, "home_slug": "valley-suns", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-06T02:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/valley-suns-vs-texas-legends/"}`
- Team-history raw sample: `{"away": "Santa Cruz Warriors", "away_score": null, "away_slug": "santa-cruz-warriors", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Texas Legends", "home_score": null, "home_slug": "texas-legends", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-10T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/santa-cruz-warriors-vs-texas-legends/"}`
- Team-history raw sample: `{"away": "Texas Legends", "away_score": null, "away_slug": "texas-legends", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Rip City Remix", "home_score": null, "home_slug": "rip-city-remix", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-12T02:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/texas-legends-vs-rip-city-remix/"}`
- Team-history raw sample: `{"away": "Texas Legends", "away_score": null, "away_slug": "texas-legends", "competition": "National Basketball Association G League", "competition_slug": "national-basketball-association-g-league", "home": "Rip City Remix", "home_score": null, "home_slug": "rip-city-remix", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-14T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/texas-legends-vs-rip-city-remix/"}`

### Football
- Pending past kickoff: 278
- Accepted finished results: 0
- Settled predictions: 0
- Still pending (all result sources): 278
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 30 attempted; 0 verified; 12 unfinished/invalid; 18 mismatched; 0 failed
- Team-history rows seen: 832
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 633, "live": 2, "postponed": 38, "upcoming": 158}`
- Team-history raw sample: `{"away": "Brasiliense", "away_score": null, "away_slug": "brasiliense", "competition": "Brazilian Brasiliense DF Division 1", "competition_slug": "brazilian-brasiliense-df-division-1", "home": "Samambaia DF", "home_score": null, "home_slug": "samambaia-df", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T18:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/samambaia-df-vs-brasiliense/dn1m1gh94xllmoe/"}`
- Team-history raw sample: `{"away": "Gama", "away_score": null, "away_slug": "gama", "competition": "Brazilian Brasiliense DF Division 1", "competition_slug": "brazilian-brasiliense-df-division-1", "home": "Brasiliense", "home_score": null, "home_slug": "brasiliense", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T21:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/brasiliense-vs-gama/2y8m4zhv37vyql0/"}`
- Team-history raw sample: `{"away": "Paranoa EC", "away_score": null, "away_slug": "paranoa-ec", "competition": "Brazilian Brasiliense DF Division 1", "competition_slug": "brazilian-brasiliense-df-division-1", "home": "Brasiliense", "home_score": null, "home_slug": "brasiliense", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-20T21:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/brasiliense-vs-paranoa-ec/zp5rzgh3jogxq82/"}`
- Team-history raw sample: `{"away": "Brasiliense", "away_score": null, "away_slug": "brasiliense", "competition": "Brazilian Brasiliense DF Division 1", "competition_slug": "brazilian-brasiliense-df-division-1", "home": "Sobradinho EC", "home_score": null, "home_slug": "sobradinho-ec", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-23T21:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/sobradinho-ec-vs-brasiliense/y0or5jh9l584qwz/"}`
- Team-history raw sample: `{"away": "Canaa EC", "away_score": null, "away_slug": "canaa-ec", "competition": "Brazilian Brasiliense DF Division 1", "competition_slug": "brazilian-brasiliense-df-division-1", "home": "Brasiliense", "home_score": null, "home_slug": "brasiliense", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-30T21:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/brasiliense-vs-canaa-ec/pxwrxlhlgny6ryk/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 0, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 3, "append_only_ledger_links_redundant_with_inline_id": 3, "eligible_linked_predictions": 5, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "matched_event_ids": 0, "not_finished_events": 3, "pending_predictions_outside_requested_window": 0, "provider_raw_records": 3, "result_date_candidates_by_sport": {"basketball": 4}, "result_dates_deferred_by_sport": {"basketball": 0}, "result_dates_rotation_offset_by_sport": {"basketball": 0}, "result_dates_selected_by_sport": {"basketball": 4}, "result_request_errors": ["basketball 2026-12-26: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-26 HTTP 400. response='{\"isSuccess\":false,\"message\":\"\",\"error\":{\"code\":\"InvalidDate\",\"name\":\"InvalidDate\",\"messag", "basketball 2026-12-27: DataSourceError: iddaa.com live-results sport_id=2 date=2026-12-27 HTTP 400. response='{\"isSuccess\":false,\"message\":\"\",\"error\":{\"code\":\"InvalidDate\",\"name\":\"InvalidDate\",\"messag"], "result_requests": 4, "settled_predictions": 0, "sidecar_linked_predictions": 0, "status": "FAILED", "unlinked_pending_predictions": 347, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
