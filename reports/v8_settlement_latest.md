# V8 latest settlement reconciliation

- Generated: 2026-12-31T18:51:02.887355+00:00
- Status: SUCCEEDED
- Pending checked: 436
- Newly settled predictions: 67
- Remaining pending: 383
- Verified finished but not yet settled: 0
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 320}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2807
- Market observations: 41386
- Overall Brier Score: 0.194666133225097
- Overall Log Loss: 0.5646785464182739
- Overall accuracy: 0.6972164500072489
- Last-10 early-warning Brier Score: 0.2171970963574532
- Active calibrators: 39
- Calibrators promoted this checkpoint: 4

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 74
- Accepted finished results: 6
- Settled predictions: 6
- Still pending (all result sources): 79
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 43 attempted; 1 verified; 31 unfinished/invalid; 11 mismatched; 0 failed
- Team-history rows seen: 926
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 570, "live": 8, "unknown": 47, "upcoming": 299}`
- Team-history raw sample: `{"away": "Troy Trojans", "away_score": "46", "away_slug": "troy-trojans", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "App State Mountaineers", "home_score": "38", "home_slug": "app-state-mountaineers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-31T18:00:00+00:00", "score": null, "status": "live", "url": "/basketball/match/troy-university-vs-appalachian-state/"}`
- Team-history raw sample: `{"away": "South Alabama Jaguars", "away_score": null, "away_slug": "south-alabama-jaguars", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "App State Mountaineers", "home_score": null, "home_slug": "app-state-mountaineers", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-02T18:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/appalachian-state-vs-south-alabama/"}`
- Team-history raw sample: `{"away": "App State Mountaineers", "away_score": null, "away_slug": "app-state-mountaineers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Arkansas State Red Wolves", "home_score": null, "home_slug": "arkansas-state-red-wolves", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-08T00:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/appalachian-state-vs-arkansas-state/"}`
- Team-history raw sample: `{"away": "App State Mountaineers", "away_score": null, "away_slug": "app-state-mountaineers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "UL Monroe Warhawks", "home_score": null, "home_slug": "ul-monroe-warhawks", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T20:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/appalachian-state-vs-louisiana-monroe-university/"}`
- Team-history raw sample: `{"away": "App State Mountaineers", "away_score": null, "away_slug": "app-state-mountaineers", "competition": "National Collegiate Athletic Association", "competition_slug": "national-collegiate-athletic-association", "home": "Old Dominion Monarchs", "home_score": null, "home_slug": "old-dominion-monarchs", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-14T00:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/old-dominion-vs-appalachian-state/"}`

### Football
- Pending past kickoff: 362
- Accepted finished results: 40
- Settled predictions: 58
- Still pending (all result sources): 304
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 45 attempted; 7 verified; 21 unfinished/invalid; 2 mismatched; 15 failed
- Team-history rows seen: 811
- Team-history parseable finished rows: 1
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"finished": 611, "live": 4, "postponed": 45, "upcoming": 151}`
- Team-history raw sample: `{"away": "Maccabi Amishav Petah Tikva", "away_score": "8", "away_slug": "maccabi-amishav-petah-tikva", "competition": "Israel C League", "competition_slug": "israel-c-league", "home": "Hapoel Bnei Lod", "home_score": "0", "home_slug": "hapoel-bnei-lod", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-31T17:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/maccabi-lroni-amishav-petah-tikva-vs-hapoel-bnei-lod/n54qllh4xd0gqvy/"}`
- Team-history raw sample: `{"away": "Hapoel Bnei Lod", "away_score": "1", "away_slug": "hapoel-bnei-lod", "competition": "Israel C League", "competition_slug": "israel-c-league", "home": "Hapoel Kiryat Ono", "home_score": "0", "home_slug": "hapoel-kiryat-ono", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-17T17:35:00+00:00", "score": null, "status": "finished", "url": "/football/match/hapoel-kiryat-ono-vs-hapoel-bnei-lod/x7lm7phxojn1m2w/"}`
- Team-history raw sample: `{"away": "Beitar Kfar Saba Shlomi", "away_score": "1", "away_slug": "beitar-kfar-saba-shlomi", "competition": "Israel C League", "competition_slug": "israel-c-league", "home": "Hapoel Bnei Lod", "home_score": "1", "home_slug": "hapoel-bnei-lod", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-10T17:00:00+00:00", "score": null, "status": "finished", "url": "/football/match/hapoel-bnei-lod-vs-beitar-kfar-saba-shlomi/jw2r09h5n7x1rz8/"}`
- Team-history raw sample: `{"away": "Hapoel Bnei Lod", "away_score": "0", "away_slug": "hapoel-bnei-lod", "competition": "Israel C League", "competition_slug": "israel-c-league", "home": "Hakoah Amidar Ramat Gan FC", "home_score": "5", "home_slug": "hakoah-amidar-ramat-gan-fc", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-06T18:30:00+00:00", "score": null, "status": "finished", "url": "/football/match/hakoah-amidar-ramat-gan-fc-vs-hapoel-bnei-lod/x7lm7phxo910m2w/"}`
- Team-history raw sample: `{"away": "Hapoel Bnei Lod", "away_score": "1", "away_slug": "hapoel-bnei-lod", "competition": "Israel C League", "competition_slug": "israel-c-league", "home": "AS Holon Mor", "home_score": "2", "home_slug": "as-holon-mor", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-01T18:55:00+00:00", "score": null, "status": "finished", "url": "/football/match/hapoel-bnei-lod-vs-as-holon-mor/l7oqdehj64d9r51/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 3, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 9, "append_only_ledger_links_redundant_with_inline_id": 7, "eligible_linked_predictions": 9, "event_ids_from_append_only_ledger": 2, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 2, "linked_predictions_outside_provider_history_by_sport": {"basketball": 2}, "matched_event_ids": 3, "not_finished_events": 5, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-28", "provider_raw_records": 8, "result_date_candidates_by_sport": {"basketball": 3, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 2}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 3, "football": 1}, "result_request_errors": [], "result_requests": 4, "settled_predictions": 3, "sidecar_linked_predictions": 2, "status": "PARTIAL_HISTORY_WINDOW", "unlinked_pending_predictions": 361, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
