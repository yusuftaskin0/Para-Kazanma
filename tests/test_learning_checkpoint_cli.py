from __future__ import annotations

import json

from scripts.run_learning_checkpoint import run_learning_checkpoint


class FakeLearningEngine:
    def __init__(self, report):
        self.report = report
        self.only_new_batch = None

    def append_evaluation(self, *, only_new_batch=False):
        self.only_new_batch = only_new_batch
        return self.report


def test_learning_checkpoint_runner_persists_only_new_ten_match_batch(tmp_path):
    report = {
        "checkpoint_status": "RECORDED",
        "settled_prediction_count": 101,
        "market_observation_count": 1700,
        "overall": {"brier": 0.19, "log_loss": 0.58, "accuracy": 0.71},
        "early_warning": {"metrics": {"count": 12, "brier": 0.21}},
        "calibration": {"active_calibrators": 2, "promoted_this_checkpoint": 1},
        "settled_prediction_milestones": [
            {"target_predictions": 30, "ready": True},
            {"target_predictions": 50, "ready": True},
            {"target_predictions": 75, "ready": True},
            {"target_predictions": 100, "ready": True},
        ],
    }
    engine = FakeLearningEngine(report)
    output = tmp_path / "reports" / "learning_checkpoint_latest.json"

    result = run_learning_checkpoint(engine, output)

    assert result == report
    assert engine.only_new_batch is True
    assert json.loads(output.read_text(encoding="utf-8")) == report
