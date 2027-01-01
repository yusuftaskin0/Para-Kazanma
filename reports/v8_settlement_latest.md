# V8 latest settlement reconciliation

- Generated: 2027-01-01T12:57:18.854045+00:00
- Status: SUCCEEDED
- Pending checked: 406
- Newly settled predictions: 36
- Remaining pending: 394
- Verified finished but not yet settled: 6
- Skipped predictions: missing/late pre-match recorded_at: 0

## Exact iddaa event links
- Ledger: {"status": "SUCCEEDED", "verified_links_available": 329}

## Learning and calibration
- Checkpoint status: RECORDED
- Unique settled predictions: 2965
- Market observations: 43750
- Overall Brier Score: 0.19631439172319312
- Overall Log Loss: 0.5688192998269032
- Overall accuracy: 0.6942628571428572
- Last-10 early-warning Brier Score: 0.21815837670408744
- Active calibrators: 39
- Calibrators promoted this checkpoint: 1

### 30/50/75/100 settled-match milestones
- 30: READY; Brier=0.2216926639141012; Log Loss=0.6367007450256256; accuracy=0.6462264150943396
- 50: READY; Brier=0.2406141064456498; Log Loss=0.6811462572178946; accuracy=0.6051136363636364
- 75: READY; Brier=0.22430747878474966; Log Loss=0.6416237650793503; accuracy=0.6432637571157496
- 100: READY; Brier=0.21880214074977455; Log Loss=0.6296663757804348; accuracy=0.6509971509971509

## By sport

### Basketball
- Pending past kickoff: 65
- Accepted finished results: 10
- Settled predictions: 4
- Still pending (all result sources): 62
- Validation errors: 0
- Pre-match recording gate skips: 6
- Detail lookups: 49 attempted; 9 verified; 19 unfinished/invalid; 21 mismatched; 0 failed
- Team-history rows seen: 651
- Team-history parseable finished rows: 0
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 2, "finished": 403, "live": 1, "unknown": 41, "upcoming": 204}`
- Team-history raw sample: `{"away": "Basketbol Brno", "away_score": null, "away_slug": "basketbol-brno", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "BK Olomoucko", "home_score": null, "home_slug": "bk-olomoucko", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T16:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/bk-olomoucko-vs-basketbol-brno/"}`
- Team-history raw sample: `{"away": "Lokomotiva Plzen", "away_score": null, "away_slug": "lokomotiva-plzen", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Basketbol Brno", "home_score": null, "home_slug": "basketbol-brno", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-03T16:30:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/lokomotiva-plzen-vs-basketbol-brno/"}`
- Team-history raw sample: `{"away": "GAPA Hradec Kralove", "away_score": null, "away_slug": "gapa-hradec-kralove", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Basketbol Brno", "home_score": null, "home_slug": "basketbol-brno", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-09T17:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/gapa-hradec-kralove-vs-basketbol-brno/"}`
- Team-history raw sample: `{"away": "USK Prague", "away_score": null, "away_slug": "usk-prague", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Basketbol Brno", "home_score": null, "home_slug": "basketbol-brno", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-15T16:00:00+00:00", "score": null, "status": "upcoming", "url": "/basketball/match/usk-prague-vs-basketbol-brno/"}`
- Team-history raw sample: `{"away": "Basketbol Brno", "away_score": "77", "away_slug": "basketbol-brno", "competition": "Narodni Basketbalova Liga", "competition_slug": "narodni-basketbalova-liga", "home": "Srsni Pisek", "home_score": "111", "home_slug": "srsni-pisek", "keys": ["away", "away_logo", "away_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2026-12-30T17:00:00+00:00", "score": null, "status": "finished", "url": "/basketball/match/srsni-pisek-vs-basketbol-brno/"}`

### Football
- Pending past kickoff: 341
- Accepted finished results: 21
- Settled predictions: 31
- Still pending (all result sources): 332
- Validation errors: 0
- Pre-match recording gate skips: 0
- Detail lookups: 60 attempted; 0 verified; 28 unfinished/invalid; 32 mismatched; 0 failed
- Team-history rows seen: 874
- Team-history parseable finished rows: 5
- Team-history exact identity mismatches: 0
- Team-history status counts: `{"cancelled": 1, "finished": 625, "live": 6, "postponed": 39, "upcoming": 203}`
- Team-history raw sample: `{"away": "Mudhar", "away_score": "0", "away_slug": "mudhar", "competition": "Saudi Arabia Division 2", "competition_slug": "saudi-arabia-division-2", "home": "Al Qwarah", "home_score": "0", "home_slug": "al-qwarah", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-01T12:25:00+00:00", "score": null, "status": "live", "url": "/football/match/team-6ypq3nh127pmd7o-vs-mudhar/2y8m4zhv07x3ql0/"}`
- Team-history raw sample: `{"away": "Al-Batin", "away_score": null, "away_slug": "al-batin", "competition": "Saudi Arabia Division 2", "competition_slug": "saudi-arabia-division-2", "home": "Al Qwarah", "home_score": null, "home_slug": "al-qwarah", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-21T12:40:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/team-6ypq3nh127pmd7o-vs-al-batin/23xmvkhyv290qg8/"}`
- Team-history raw sample: `{"away": "Al Qwarah", "away_score": null, "away_slug": "al-qwarah", "competition": "Saudi Arabia Division 2", "competition_slug": "saudi-arabia-division-2", "home": "Baish", "home_score": null, "home_slug": "baish", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-01-28T13:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/team-6ypq3nh127pmd7o-vs-team-pxwrxlhv6xwryk0/l7oqdehjyx27r51/"}`
- Team-history raw sample: `{"away": "Al-Qalah", "away_score": null, "away_slug": "al-qalah", "competition": "Saudi Arabia Division 2", "competition_slug": "saudi-arabia-division-2", "home": "Al Qwarah", "home_score": null, "home_slug": "al-qwarah", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-03T12:50:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/team-6ypq3nh127pmd7o-vs-al-qalah/8yomo4hye84kq0j/"}`
- Team-history raw sample: `{"away": "Al Qwarah", "away_score": null, "away_slug": "al-qwarah", "competition": "Saudi Arabia Division 2", "competition_slug": "saudi-arabia-division-2", "home": "Al Safa", "home_score": null, "home_slug": "al-safa", "keys": ["away", "away_logo", "away_score", "away_shootout_score", "away_slug", "competition", "competition_logo", "competition_popular", "competition_slug", "country", "country_logo", "country_slug", "coverage_mlive", "home", "home_logo", "home_score", "home_shootout_score", "home_slug", "live_minute", "status", "status_text", "time", "url"], "kickoff": "2027-02-10T19:00:00+00:00", "score": null, "status": "upcoming", "url": "/football/match/team-6ypq3nh127pmd7o-vs-al-safa/zp5rzgh3yow6q82/"}`

## Secondary result providers
- iddaa.com: {"accepted_finished_results": 1, "ambiguous_event_ids": 0, "append_only_ledger_inline_conflicts": 0, "append_only_ledger_invalid_ids": 0, "append_only_ledger_links_available_for_pending_predictions": 11, "append_only_ledger_links_redundant_with_inline_id": 7, "eligible_linked_predictions": 9, "event_ids_from_append_only_ledger": 4, "invalid_score_events": 0, "linked_predictions_outside_provider_history": 4, "linked_predictions_outside_provider_history_by_sport": {"basketball": 4}, "matched_event_ids": 1, "not_finished_events": 6, "pending_predictions_outside_requested_window": 0, "provider_history_lookback_days": 3, "provider_history_start_date": "2026-12-29", "provider_raw_records": 7, "result_date_candidates_by_sport": {"basketball": 2, "football": 1}, "result_dates_deferred_by_sport": {"basketball": 0, "football": 0}, "result_dates_outside_provider_history_by_sport": {"basketball": 3}, "result_dates_rotation_offset_by_sport": {"basketball": 0, "football": 0}, "result_dates_selected_by_sport": {"basketball": 2, "football": 1}, "result_request_errors": [], "result_requests": 3, "settled_predictions": 1, "sidecar_linked_predictions": 4, "status": "PARTIAL_HISTORY_WINDOW", "unlinked_pending_predictions": 358, "unmatched_finished_results": 0, "verified_finished_not_yet_settled": 0}

## Safety
Only provider-verified finished events with exact fixture identity are settled. Upcoming, cancelled, delayed, ambiguous, or mismatched events remain pending; no score is inferred.
