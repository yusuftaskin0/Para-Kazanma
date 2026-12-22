from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime, timedelta, timezone
import tempfile
import unittest

from scripts.engine.data.iddaa_com import IddaaComOddsProvider
from scripts.probe_iddaa_com_matching import (
    load_saved_prediction_rows,
    probe_targeted_competition_fixtures,
)


class SavedPredictionLoaderTests(unittest.TestCase):
    def test_targeted_probe_fetches_unfiltered_daily_fixtures_and_checks_exact_identity(self):
        kickoff = datetime(2026, 12, 24, 18, 0, tzinfo=timezone.utc)

        class FakeIddaa:
            def list_competitions(self):
                return [{"i": 7, "n": "Premier League"}]

            def get_events(self, sport_id):
                if sport_id != 1:
                    return []
                return [{
                    "i": 123, "mbc": 1, "d": kickoff.timestamp(),
                    "ci": 7, "hn": "Home FC", "an": "Away FC",
                }]

        class FakeSportScore:
            def __init__(self):
                self.calls = []

            def get_fixtures(self, **kwargs):
                self.calls.append(kwargs)
                return [{
                    "id": "provider-123", "home": "Home FC", "away": "Away FC",
                    "competition": "English Premier League",
                    "start_time": kickoff.isoformat(),
                }]

        sportscore = FakeSportScore()
        provider = IddaaComOddsProvider(
            object(), league_map={"English Premier League": "Premier League"}
        )
        result = probe_targeted_competition_fixtures(
            sportscore, FakeIddaa(), provider, [],
            now=kickoff - timedelta(days=1), max_queries=4,
        )

        self.assertEqual(len(sportscore.calls), 1)
        self.assertNotIn("competition", sportscore.calls[0])
        self.assertEqual(result["queries_made"], 1)
        self.assertEqual(len(result["exact_event_matches"]), 1)
        self.assertEqual(
            result["exact_event_matches"][0]["provider_match_id"], "provider-123"
        )

    def test_targeted_probe_uses_team_filter_when_daily_cap_misses_event(self):
        kickoff = datetime(2026, 12, 24, 18, 0, tzinfo=timezone.utc)

        class FakeIddaa:
            def list_competitions(self):
                return [{"i": 7, "n": "Premier League"}]

            def get_events(self, sport_id):
                if sport_id != 1:
                    return []
                return [{
                    "i": 124, "mbc": 1, "d": kickoff.timestamp(),
                    "ci": 7, "hn": "Home FC", "an": "Away FC",
                }]

        class FakeSportScore:
            def __init__(self):
                self.calls = []

            def get_fixtures(self, **kwargs):
                self.calls.append(kwargs)
                if "team" not in kwargs:
                    return []
                return [{
                    "id": "provider-124", "home": "Home FC", "away": "Away FC",
                    "competition": "English Premier League",
                    "start_time": kickoff.isoformat(),
                }]

        sportscore = FakeSportScore()
        provider = IddaaComOddsProvider(
            object(), league_map={"English Premier League": "Premier League"}
        )
        result = probe_targeted_competition_fixtures(
            sportscore, FakeIddaa(), provider, [],
            now=kickoff - timedelta(days=1), max_queries=8,
        )

        self.assertEqual(len(sportscore.calls), 2)
        self.assertNotIn("competition", sportscore.calls[0])
        self.assertEqual(sportscore.calls[1]["team"], "Home FC")
        self.assertEqual(len(result["exact_event_matches"]), 1)
        self.assertEqual(
            result["exact_event_matches"][0]["provider_match_id"], "provider-124"
        )

    def test_loads_jsonl_objects_in_order(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "predictions.jsonl"
            expected = [
                {"prediction_id": "one", "sport": "football"},
                {"prediction_id": "two", "sport": "basketball"},
            ]
            path.write_text(
                "\n".join(json.dumps(row) for row in expected) + "\n",
                encoding="utf-8",
            )
            self.assertEqual(load_saved_prediction_rows(path), expected)

    def test_missing_file_returns_empty_list_for_first_run(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.jsonl"
            self.assertEqual(load_saved_prediction_rows(path), [])

    def test_invalid_json_fails_closed_with_line_number(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "predictions.jsonl"
            path.write_text('{"prediction_id":"ok"}\n{bad json}\n', encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "line 2"):
                load_saved_prediction_rows(path)

    def test_non_object_record_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "predictions.jsonl"
            path.write_text('[]\n', encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "not an object"):
                load_saved_prediction_rows(path)


if __name__ == "__main__":
    unittest.main()
