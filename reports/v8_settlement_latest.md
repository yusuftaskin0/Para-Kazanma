# V8 latest settlement reconciliation

- Generated: 2026-12-31T10:37:15.143186+00:00
- Status: SUCCEEDED
- Pending checked: 337
- Newly settled predictions: 8
- Remaining pending: 329
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 320}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2732
- Market observations: 40316
- Overall Brier Score: 0.19438637391966604
- Overall Log Loss: 0.5638541366232268
- Overall accuracy: 0.6978866951086418
- Last-10 early-warning Brier Score: 0.22334376375621598
- Active calibrators: 38
- Calibrators promoted this checkpoint: 1

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 65
- Accepted finished results: 8
- Settled predictions: 8
- Still pending (all result sources): 57
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 38 attempted; 8 verified; 23 unfinished/invalid; 7 mismatched; 0 failed
- Team-history rows seen: 763
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 472, "unknown": 43, "upcoming": 246}`
- Team-history raw sample: `{"away": "UNC Asheville", "away_score": null, "away_slug": "unc-asheville", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "South Carolina Upstate", "home_score": null, "home_slug": "south-carolina-upstate", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-01T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/unc-asheville-vs-south-carolina-upstate/"}`
- Team-history raw sample: `{"away": "South Carolina Upstate", "away_score": null, "away_slug": "south-carolina-upstate", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "High Point", "home_score": null, "home_slug": "high-point", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/high-point-vs-south-carolina-upstate/"}`
- Team-history raw sample: `{"away": "Radford", "away_score": null, "away_slug": "radford", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "South Carolina Upstate", "home_score": null, "home_slug": "south-carolina-upstate", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-06T05:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/radford-vs-south-carolina-upstate/"}`
- Team-history raw sample: `{"away": "Winthrop", "away_score": null, "away_slug": "winthrop", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "South Carolina Upstate", "home_score": null, "home_slug": "south-carolina-upstate", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T05:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/south-carolina-upstate-vs-winthrop/"}`
- Team-history raw sample: `{"away": "South Carolina Upstate", "away_score": null, "away_slug": "south-carolina-upstate", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Charleston Southern", "home_score": null, "home_slug": "charleston-southern", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-14T00:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/charleston-southern-vs-south-carolina-upstate/"}`

### Football
- Pending past kickoff: 272
- Accepted finished results: 0
- Settled predictions: 0
- Still pending (all result sources): 272
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 30 attempted; 0 verified; 8 unfinished/invalid; 22 mismatched; 0 failed
- Team-history rows seen: 849
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 633, "postponed": 40, "upcoming": 176}`
- Team-history raw sample: `{"away": "Ponte Preta", "away_score": null, "away_slug": "ponte-preta", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Marilia Ac", "home_score": null, "home_slug": "marilia-ac", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-15T22:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/marilia-ac-vs-ponte-preta/4wyrn4hye45vq86/"}`
- Team-history raw sample: `{"away": "Taubate", "away_score": null, "away_slug": "taubate", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Ponte Preta", "home_score": null, "home_slug": "ponte-preta", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-23T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/taubate-vs-ponte-preta/8yomo4hykv6gq0j/"}`
- Team-history raw sample: `{"away": "Ponte Preta", "away_score": null, "away_slug": "ponte-preta", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Linense(BRA)", "home_score": null, "home_slug": "linensebra", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-28T22:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/ponte-preta-vs-linensebra/x7lm7phxowd2m2w/"}`
- Team-history raw sample: `{"away": "Osasco Sporting", "away_score": null, "away_slug": "osasco-sporting", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Ponte Preta", "home_score": null, "home_slug": "ponte-preta", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-31T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/ponte-preta-vs-osasco-sporting/vjxm8ghkg8d0r6o/"}`
- Team-history raw sample: `{"away": "Ponte Preta", "away_score": null, "away_slug": "ponte-preta", "competition": "Brazilian Campeonato Paulista A2", "competition_slug": "brazilian-campeonato-paulista-a2", "home": "Ituano  SP", "home_score": null, "home_slug": "ituano-sp", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-06T21:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/ponte-preta-vs-ituano-sp/4jwq2ghgkxw8m0v/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 0, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 4, "append_only_ledger_links_redundant_with_inline_id": 4, "eligible_linked_predictions": 4, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 2, "linked_predictions_outside_provider_history_by_sport": {"basketball": 2}, "matched_event_ids": 0, "not_finished_events": 4, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-28", "provider_raw_records": 4, "result_date_candidates_by_sport": {"basketball": 3}, "result_dates_deferred_by_sport": {"basketball": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 2}, "result_dates_rotation_offset_by_sport": {"basketball": 0}, "result_dates_selected_by_sport": {"basketball": 3}, "result_request_errors": [], "result_requests": 3, "settled_predictions": 0, "sidecar_linked_predictions": 0, "status": "HISTORY_WINDOW_LIMITED", "unlinked_pending_predictions": 323, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
