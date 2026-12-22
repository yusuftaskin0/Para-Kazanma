from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from scripts.probe_iddaa_com_matching import load_saved_prediction_rows


class SavedPredictionLoaderTests(unittest.TestCase):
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
