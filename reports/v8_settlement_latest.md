# V8 latest settlement reconciliation

- Generated: 2027-01-01T01:09:51.147593+00:00
- Status: SUCCEEDED
- Pending checked: 441
- Newly settled predictions: 59
- Remaining pending: 382
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 320}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2866
- Market observations: 42290
- Overall Brier Score: 0.19557816174985984
- Overall Log Loss: 0.5669100249586811
- Overall accuracy: 0.6954126270986049
- Last-10 early-warning Brier Score: 0.2339557253976495
- Active calibrators: 39
- Calibrators promoted this checkpoint: 1

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 122
- Accepted finished results: 36
- Settled predictions: 36
- Still pending (all result sources): 83
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 43 attempted; 15 verified; 25 unfinished/invalid; 3 mismatched; 0 failed
- Team-history rows seen: 992
- Team-history parseable finished rows: 3
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 623, "live": 5, "unknown": 34, "upcoming": 329}`
- Team-history raw sample: `{"away": "Srsni Pisek", "away_score": null, "away_slug": "srsni-pisek", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "BK Decin", "home_score": null, "home_slug": "bk-decin", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T17:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/bk-decin-vs-srsni-pisek/"}`
- Team-history raw sample: `{"away": "Slavia Prague ERA NBK", "away_score": null, "away_slug": "slavia-prague-era-nbk", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Srsni Pisek", "home_score": null, "home_slug": "srsni-pisek", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-08T16:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/srsni-pisek-vs-slavia-prague-era-nbk/"}`
- Team-history raw sample: `{"away": "BK Olomoucko", "away_score": null, "away_slug": "bk-olomoucko", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Srsni Pisek", "home_score": null, "home_slug": "srsni-pisek", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T17:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/bk-olomoucko-vs-srsni-pisek/"}`
- Team-history raw sample: `{"away": "Basketbol Brno", "away_score": "77", "away_slug": "basketbol-brno", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Srsni Pisek", "home_score": "111", "home_slug": "srsni-pisek", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-30T17:00:00+00:00", "score": null, "status": "finished", "url": "/basketball/match/srsni-pisek-vs-basketbol-brno/"}`
- Team-history raw sample: `{"away": "Srsni Pisek", "away_score": "92", "away_slug": "srsni-pisek", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Slavia Prague ERA NBK", "home_score": "86", "home_slug": "slavia-prague-era-nbk", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-27T14:00:00+00:00", "score": null, "status": "finished", "url": "/basketball/match/srsni-pisek-vs-slavia-prague-era-nbk/"}`

### Football
- Pending past kickoff: 319
- Accepted finished results: 13
- Settled predictions: 20
- Still pending (all result sources): 299
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 46 attempted; 2 verified; 26 unfinished/invalid; 2 mismatched; 16 failed
- Team-history rows seen: 850
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 635, "postponed": 36, "upcoming": 179}`
- Team-history raw sample: `{"away": "Ponte Preta", "away_score": null, "away_slug": "ponte-preta", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Marilia Ac", "home_score": null, "home_slug": "marilia-ac", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-15T22:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/marilia-ac-vs-ponte-preta/4wyrn4hye45vq86/"}`
- Team-history raw sample: `{"away": "Taubate", "away_score": null, "away_slug": "taubate", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Ponte Preta", "home_score": null, "home_slug": "ponte-preta", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-23T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/taubate-vs-ponte-preta/8yomo4hykv6gq0j/"}`
- Team-history raw sample: `{"away": "Ponte Preta", "away_score": null, "away_slug": "ponte-preta", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Linense(BRA)", "home_score": null, "home_slug": "linensebra", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-28T22:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/ponte-preta-vs-linensebra/x7lm7phxowd2m2w/"}`
- Team-history raw sample: `{"away": "Osasco Sporting", "away_score": null, "away_slug": "osasco-sporting", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Ponte Preta", "home_score": null, "home_slug": "ponte-preta", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-31T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/ponte-preta-vs-osasco-sporting/vjxm8ghkg8d0r6o/"}`
- Team-history raw sample: `{"away": "Ponte Preta", "away_score": null, "away_slug": "ponte-preta", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Ituano  SP", "home_score": null, "home_slug": "ituano-sp", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-06T21:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/ponte-preta-vs-ituano-sp/4jwq2ghgkxw8m0v/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 3, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 9, "append_only_ledger_links_redundant_with_inline_id": 9, "eligible_linked_predictions": 7, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 4, "linked_predictions_outside_provider_history_by_sport": {"basketball": 4}, "matched_event_ids": 3, "not_finished_events": 4, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-29", "provider_raw_records": 7, "result_date_candidates_by_sport": {"basketball": 3}, "result_dates_deferred_by_sport": {"basketball": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 3}, "result_dates_rotation_offset_by_sport": {"basketball": 0}, "result_dates_selected_by_sport": {"basketball": 3}, "result_request_errors": [], "result_requests": 3, "settled_predictions": 3, "sidecar_linked_predictions": 0, "status": "PARTIAL_HISTORY_WINDOW", "unlinked_pending_predictions": 374, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
