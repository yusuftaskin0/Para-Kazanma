# V8 latest settlement reconciliation

- Generated: 2026-12-31T08:46:38.926692+00:00
- Status: SUCCEEDED
- Pending checked: 358
- Newly settled predictions: 12
- Remaining pending: 346
- Verified finished but not yet settled: 6
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 272}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2713
- Market observations: 40026
- Overall Brier Score: 0.19416912618063234
- Overall Log Loss: 0.563315863566366
- Overall accuracy: 0.6982961075301054
- Last-10 early-warning Brier Score: 0.21784912299859022
- Active calibrators: 38
- Calibrators promoted this checkpoint: 3

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 76
- Accepted finished results: 14
- Settled predictions: 8
- Still pending (all result sources): 68
- Validation errors: 0
- Pre-match recording gate skips: 6
- Detail lookups: 46 attempted; 14 verified; 20 unfinished/invalid; 12 mismatched; 0 failed
- Team-history rows seen: 874
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 541, "live": 1, "unknown": 45, "upcoming": 285}`
- Team-history raw sample: `{"away": "Denain Voltaire", "away_score": null, "away_slug": "denain-voltaire", "competition": "Ligue Nationale de Basket Pro B", "competition_slug": "ligue-nationale-de-basket-pro-b", "home": "Saint-Chamond", "home_score": null, "home_slug": "saint-chamond", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-08T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/saint-chamond-vs-denain-voltaire/"}`
- Team-history raw sample: `{"away": "Saint-Chamond", "away_score": null, "away_slug": "saint-chamond", "competition": "Ligue Nationale de Basket Pro B", "competition_slug": "ligue-nationale-de-basket-pro-b", "home": "UJAP Quimper", "home_score": null, "home_slug": "ujap-quimper", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-12T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/saint-chamond-vs-ujap-quimper/"}`
- Team-history raw sample: `{"away": "Saint-Chamond", "away_score": null, "away_slug": "saint-chamond", "competition": "Ligue Nationale de Basket Pro B", "competition_slug": "ligue-nationale-de-basket-pro-b", "home": "UJAP Quimper", "home_score": null, "home_slug": "ujap-quimper", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-15T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/saint-chamond-vs-ujap-quimper/"}`
- Team-history raw sample: `{"away": "Denain Voltaire", "away_score": null, "away_slug": "denain-voltaire", "competition": "Ligue Nationale de Basket Pro B", "competition_slug": "ligue-nationale-de-basket-pro-b", "home": "Saint-Chamond", "home_score": null, "home_slug": "saint-chamond", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-22T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/saint-chamond-vs-denain-voltaire/"}`
- Team-history raw sample: `{"away": "Saint-Chamond", "away_score": null, "away_slug": "saint-chamond", "competition": "Ligue Nationale de Basket Pro B", "competition_slug": "ligue-nationale-de-basket-pro-b", "home": "Loyola-New Orleans", "home_score": null, "home_slug": "loyola-new-orleans", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-29T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/saint-chamond-vs-loyola-new-orleans/"}`

### Football
- Pending past kickoff: 282
- Accepted finished results: 4
- Settled predictions: 4
- Still pending (all result sources): 278
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 59 attempted; 1 verified; 28 unfinished/invalid; 1 mismatched; 29 failed
- Team-history rows seen: 810
- Team-history parseable finished rows: 1
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 618, "live": 1, "postponed": 51, "upcoming": 140}`
- Team-history raw sample: `{"away": "Progres Sakiet Eddaier", "away_score": null, "away_slug": "progres-sakiet-eddaier", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "Etoile Metlaoui", "home_score": null, "home_slug": "etoile-metlaoui", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T13:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/etoile-metlaoui-vs-progres-sakiet-eddaier/x7lm7phjl9xjm2w/"}`
- Team-history raw sample: `{"away": "U.S.Monastir", "away_score": null, "away_slug": "usmonastir", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "Etoile Metlaoui", "home_score": null, "home_slug": "etoile-metlaoui", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T16:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/etoile-metlaoui-vs-usmonastir/y0or5jh8vg9yqwz/"}`
- Team-history raw sample: `{"away": "Etoile Metlaoui", "away_score": null, "away_slug": "etoile-metlaoui", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "Esperance Sportive de Tunis", "home_score": null, "home_slug": "esperance-sportive-de-tunis", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-16T16:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/esperance-sportive-de-tunis-vs-etoile-metlaoui/ednm9whwjgokryo/"}`
- Team-history raw sample: `{"away": "Etoile Metlaoui", "away_score": "1", "away_slug": "etoile-metlaoui", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "CS Sfaxien", "home_score": "1", "home_slug": "cs-sfaxien", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-27T13:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/cs-sfaxien-vs-etoile-metlaoui/4wyrn4h6jvyeq86/"}`
- Team-history raw sample: `{"away": "C.A.Bizertin", "away_score": "1", "away_slug": "cabizertin", "competition": "Tunisian Professional League 1", "competition_slug": "tunisian-professional-league-1", "home": "Etoile Metlaoui", "home_score": "0", "home_slug": "etoile-metlaoui", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-19T13:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/cabizertin-vs-etoile-metlaoui/ednm9whwjgwnryo/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 0, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 6, "append_only_ledger_links_redundant_with_inline_id": 4, "eligible_linked_predictions": 6, "event_ids_from_append_only_ledger": 2, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 2, "linked_predictions_outside_provider_history_by_sport": {"basketball": 2}, "matched_event_ids": 0, "not_finished_events": 5, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-28", "provider_raw_records": 5, "result_date_candidates_by_sport": {"basketball": 3, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 2}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 3, "football": 1}, "result_request_errors": [], "result_requests": 4, "settled_predictions": 0, "sidecar_linked_predictions": 2, "status": "HISTORY_WINDOW_LIMITED", "unlinked_pending_predictions": 338, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
