# V8 latest settlement reconciliation

- Generated: 2027-01-02T00:59:59.805801+00:00
- Status: SUCCEEDED
- Pending checked: 405
- Newly settled predictions: 31
- Remaining pending: 374
- Verified finished but not yet settled: 6
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 329}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 3120
- Market observations: 45982
- Overall Brier Score: 0.19667647560356058
- Overall Log Loss: 0.5701030612231891
- Overall accuracy: 0.6944674002870689
- Last-10 early-warning Brier Score: 0.16496103860940636
- Active calibrators: 41
- Calibrators promoted this checkpoint: 0

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 75
- Accepted finished results: 23
- Settled predictions: 17
- Still pending (all result sources): 58
- Validation errors: 0
- Pre-match recording gate skips: 6
- Detail lookups: 46 attempted; 11 verified; 17 unfinished/invalid; 18 mismatched; 0 failed
- Team-history rows seen: 663
- Team-history parseable finished rows: 2
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 399, "live": 2, "unknown": 50, "upcoming": 210}`
- Team-history raw sample: `{"away": "MZT Skopje", "away_score": null, "away_slug": "mzt-skopje", "competition": "Adriatic Basketball D2", "competition_slug": "adriatic-basketball-d2", "home": "Sloboda", "home_score": null, "home_slug": "sloboda", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-14T17:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/sloboda-vs-mzt-skopje/"}`
- Team-history raw sample: `{"away": "MZT Skopje", "away_score": null, "away_slug": "mzt-skopje", "competition": "Adriatic Basketball D2", "competition_slug": "adriatic-basketball-d2", "home": "Sloboda", "home_score": null, "home_slug": "sloboda", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-14T17:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/sloboda-vs-mzt-skopje/"}`
- Team-history raw sample: `{"away": "BC Strumica 2005", "away_score": null, "away_slug": "bc-strumica-2005", "competition": "Macedonian First League", "competition_slug": "macedonian-first-league", "home": "MZT Skopje", "home_score": null, "home_slug": "mzt-skopje", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-26T16:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/bc-strumica-2005-vs-mzt-skopje/"}`
- Team-history raw sample: `{"away": "Sutjeska", "away_score": null, "away_slug": "sutjeska", "competition": "Adriatic Basketball D2", "competition_slug": "adriatic-basketball-d2", "home": "MZT Skopje", "home_score": null, "home_slug": "mzt-skopje", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-28T17:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/mzt-skopje-vs-sutjeska/"}`
- Team-history raw sample: `{"away": "Sutjeska", "away_score": null, "away_slug": "sutjeska", "competition": "Adriatic Basketball D2", "competition_slug": "adriatic-basketball-d2", "home": "MZT Skopje", "home_score": null, "home_slug": "mzt-skopje", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-28T17:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/mzt-skopje-vs-sutjeska/"}`

### Football
- Pending past kickoff: 330
- Accepted finished results: 8
- Settled predictions: 12
- Still pending (all result sources): 316
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 47 attempted; 0 verified; 26 unfinished/invalid; 4 mismatched; 17 failed
- Team-history rows seen: 868
- Team-history parseable finished rows: 8
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 617, "postponed": 49, "upcoming": 202}`
- Team-history raw sample: `{"away": "Etehad Alreef", "away_score": null, "away_slug": "etehad-alreef", "competition": "Bahrain Division 2", "competition_slug": "bahrain-division-2", "home": "Isa Town", "home_score": null, "home_slug": "isa-town", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T15:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/etehad-alreef-vs-isa-town/l7oqdehj40v6r51/"}`
- Team-history raw sample: `{"away": "Isa Town", "away_score": "1", "away_slug": "isa-town", "competition": "Bahrain Division 2", "competition_slug": "bahrain-division-2", "home": "Al-Ittihad(BHR)", "home_score": "2", "home_slug": "al-ittihadbhr", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-23T16:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/al-ittihadbhr-vs-isa-town/ednm9wh59ppzryo/"}`
- Team-history raw sample: `{"away": "Qalali", "away_score": "0", "away_slug": "qalali", "competition": "Bahrain Division 2", "competition_slug": "bahrain-division-2", "home": "Isa Town", "home_score": "4", "home_slug": "isa-town", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-15T16:30:00+00:00", "score": null, "status": "finished", "url": "/football/match/qalali-vs-isa-town/jw2r09h5n77grz8/"}`
- Team-history raw sample: `{"away": "Isa Town", "away_score": "1", "away_slug": "isa-town", "competition": "Bahrain Division 2", "competition_slug": "bahrain-division-2", "home": "Buri", "home_score": "0", "home_slug": "buri", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-01T16:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/buri-vs-isa-town/23xmvkhyo3zxqg8/"}`
- Team-history raw sample: `{"away": "Busaiteen", "away_score": "1", "away_slug": "busaiteen", "competition": "Bahrain Division 2", "competition_slug": "bahrain-division-2", "home": "Isa Town", "home_score": "2", "home_slug": "isa-town", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-11-20T16:30:00+00:00", "score": null, "status": "finished", "url": "/football/match/busaiteen-vs-isa-town/4wyrn4hy86kxq86/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 2, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 7, "append_only_ledger_links_redundant_with_inline_id": 7, "eligible_linked_predictions": 5, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 4, "linked_predictions_outside_provider_history_by_sport": {"basketball": 4}, "matched_event_ids": 2, "not_finished_events": 3, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-30", "provider_raw_records": 5, "result_date_candidates_by_sport": {"basketball": 2, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 3}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 2, "football": 1}, "result_request_errors": [], "result_requests": 3, "settled_predictions": 2, "sidecar_linked_predictions": 0, "status": "PARTIAL_HISTORY_WINDOW", "unlinked_pending_predictions": 367, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
