# V8 latest settlement reconciliation

- Generated: 2027-01-01T07:42:57.886831+00:00
- Status: SUCCEEDED
- Pending checked: 345
- Newly settled predictions: 0
- Remaining pending: 345
- Verified finished but not yet settled: 6
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 329}

## Learning and calibration
- Checkpoint status: NO_NEW_SETTLED_BATCH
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
- Pending past kickoff: 60
- Accepted finished results: 6
- Settled predictions: 0
- Still pending (all result sources): 60
- Validation errors: 0
- Pre-match recording gate skips: 6
- Detail lookups: 38 attempted; 6 verified; 19 unfinished/invalid; 13 mismatched; 0 failed
- Team-history rows seen: 697
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 433, "unknown": 42, "upcoming": 220}`
- Team-history raw sample: `{"away": "Cal Poly Mustangs", "away_score": null, "away_slug": "cal-poly-mustangs", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "California Baptist Lancers", "home_score": null, "home_slug": "california-baptist-lancers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/cal-baptist-vs-cal-poly/"}`
- Team-history raw sample: `{"away": "California Baptist Lancers", "away_score": null, "away_slug": "california-baptist-lancers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Cal State Northridge Matadors", "home_score": null, "home_slug": "cal-state-northridge-matadors", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-08T03:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/cal-state-northridge-vs-cal-baptist/"}`
- Team-history raw sample: `{"away": "California Baptist Lancers", "away_score": null, "away_slug": "california-baptist-lancers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Cal State Bakersfield Roadrunners", "home_score": null, "home_slug": "cal-state-bakersfield-roadrunners", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T22:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/cal-state-bakersfield-vs-cal-baptist/"}`
- Team-history raw sample: `{"away": "UC Irvine Anteaters", "away_score": null, "away_slug": "uc-irvine-anteaters", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "California Baptist Lancers", "home_score": null, "home_slug": "california-baptist-lancers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-15T03:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/california-irvine-vs-cal-baptist/"}`
- Team-history raw sample: `{"away": "UC San Diego Tritons", "away_score": null, "away_slug": "uc-san-diego-tritons", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "California Baptist Lancers", "home_score": null, "home_slug": "california-baptist-lancers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-17T01:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/cal-baptist-vs-uc-san-diego/"}`

### Football
- Pending past kickoff: 285
- Accepted finished results: 0
- Settled predictions: 0
- Still pending (all result sources): 285
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 38 attempted; 0 verified; 11 unfinished/invalid; 19 mismatched; 8 failed
- Team-history rows seen: 846
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 618, "live": 2, "postponed": 52, "upcoming": 174}`
- Team-history raw sample: `{"away": "US Ben Guerdane", "away_score": null, "away_slug": "us-ben-guerdane", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "Etoile Sahel", "home_score": null, "home_slug": "etoile-sahel", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T13:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/us-ben-guerdane-vs-etoile-sahel/pxwrxlhy6zl3ryk/"}`
- Team-history raw sample: `{"away": "Etoile Sahel", "away_score": null, "away_slug": "etoile-sahel", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "C.A.Bizertin", "home_score": null, "home_slug": "cabizertin", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T16:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/cabizertin-vs-etoile-sahel/3glrw7hnxz4gqdy/"}`
- Team-history raw sample: `{"away": "Progres Sakiet Eddaier", "away_score": null, "away_slug": "progres-sakiet-eddaier", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "Etoile Sahel", "home_score": null, "home_slug": "etoile-sahel", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T16:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/progres-sakiet-eddaier-vs-etoile-sahel/965mkyhkjnw4r1g/"}`
- Team-history raw sample: `{"away": "Etoile Sahel", "away_score": "1", "away_slug": "etoile-sahel", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "Esperance Sportive Zarzis", "home_score": "1", "home_slug": "esperance-sportive-zarzis", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-27T13:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/esperance-sportive-zarzis-vs-etoile-sahel/dj2ryohlwn72q1z/"}`
- Team-history raw sample: `{"away": "Stade tunisien", "away_score": "1", "away_slug": "stade-tunisien", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "Etoile Sahel", "home_score": "1", "home_slug": "etoile-sahel", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-20T13:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/stade-tunisien-vs-etoile-sahel/zp5rzghgnxgeq82/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 0, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 4, "append_only_ledger_links_redundant_with_inline_id": 4, "eligible_linked_predictions": 2, "event_ids_from_append_only_ledger": 0, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 4, "linked_predictions_outside_provider_history_by_sport": {"basketball": 4}, "matched_event_ids": 0, "not_finished_events": 2, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-29", "provider_raw_records": 2, "result_date_candidates_by_sport": {"basketball": 2}, "result_dates_deferred_by_sport": {"basketball": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 3}, "result_dates_rotation_offset_by_sport": {"basketball": 0}, "result_dates_selected_by_sport": {"basketball": 2}, "result_request_errors": [], "result_requests": 2, "settled_predictions": 0, "sidecar_linked_predictions": 0, "status": "HISTORY_WINDOW_LIMITED", "unlinked_pending_predictions": 339, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
