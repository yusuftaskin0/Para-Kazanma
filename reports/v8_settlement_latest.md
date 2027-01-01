# V8 latest settlement reconciliation

- Generated: 2027-01-01T08:24:34.195634+00:00
- Status: SUCCEEDED
- Pending checked: 347
- Newly settled predictions: 11
- Remaining pending: 345
- Verified finished but not yet settled: 6
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 329}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2929
- Market observations: 43236
- Overall Brier Score: 0.1960119727486621
- Overall Log Loss: 0.5680731179019484
- Overall accuracy: 0.6947682486816542
- Last-10 early-warning Brier Score: 0.2218455014850482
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
- Detail lookups: 51 attempted; 6 verified; 27 unfinished/invalid; 18 mismatched; 0 failed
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
- Pending past kickoff: 287
- Accepted finished results: 8
- Settled predictions: 10
- Still pending (all result sources): 285
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 51 attempted; 2 verified; 18 unfinished/invalid; 19 mismatched; 12 failed
- Team-history rows seen: 882
- Team-history parseable finished rows: 5
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 647, "postponed": 29, "upcoming": 205}`
- Team-history raw sample: `{"away": "Olympic Azzaweya", "away_score": null, "away_slug": "olympic-azzaweya", "competition": "Libyan Premier League", "competition_slug": "libyan-premier-league", "home": "Al-Ahli tripoli", "home_score": null, "home_slug": "al-ahli-tripoli", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T13:30:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/olympic-azzaweya-vs-al-ahli-tripoli/6ypq3nhk0oglmd7/"}`
- Team-history raw sample: `{"away": "Al-Ahli tripoli", "away_score": null, "away_slug": "al-ahli-tripoli", "competition": "Libyan Premier League", "competition_slug": "libyan-premier-league", "home": "Al Ittihad SC", "home_score": null, "home_slug": "al-ittihad-sc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-07T14:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/al-ahli-tripoli-vs-al-ittihadlby/k82rekh2v4nprep/"}`
- Team-history raw sample: `{"away": "Durban City FC", "away_score": null, "away_slug": "durban-city-fc", "competition": "CAF Confederation Cup", "competition_slug": "caf-confederation-cup", "home": "Al-Ahli tripoli", "home_score": null, "home_slug": "al-ahli-tripoli", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-08T16:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/al-ahli-tripoli-vs-durban-city-fc/y0or5jh9lv8oqwz/"}`
- Team-history raw sample: `{"away": "Azam", "away_score": null, "away_slug": "azam", "competition": "CAF Confederation Cup", "competition_slug": "caf-confederation-cup", "home": "Al-Ahli tripoli", "home_score": null, "home_slug": "al-ahli-tripoli", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-15T16:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/al-ahli-tripoli-vs-azam/n54qllh42lnpqvy/"}`
- Team-history raw sample: `{"away": "Asswehly SC", "away_score": null, "away_slug": "asswehly-sc", "competition": "Libyan Premier League", "competition_slug": "libyan-premier-league", "home": "Al-Ahli tripoli", "home_score": null, "home_slug": "al-ahli-tripoli", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-21T14:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/asswehly-sc-vs-al-ahli-tripoli/3glrw7h4w56lqdy/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 1, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 6, "append_only_ledger_links_redundant_with_inline_id": 4, "eligible_linked_predictions": 4, "event_ids_from_append_only_ledger": 2, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 4, "linked_predictions_outside_provider_history_by_sport": {"basketball": 4}, "matched_event_ids": 1, "not_finished_events": 2, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-29", "provider_raw_records": 3, "result_date_candidates_by_sport": {"basketball": 2, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 3}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 2, "football": 1}, "result_request_errors": [], "result_requests": 3, "settled_predictions": 1, "sidecar_linked_predictions": 2, "status": "PARTIAL_HISTORY_WINDOW", "unlinked_pending_predictions": 329, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
