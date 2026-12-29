"""Run one append-only V8 learning/calibration checkpoint after settlement."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scripts.engine.config import (
    MODEL_STATE_FILE,
    PERFORMANCE_HISTORY_FILE,
    PREDICTIONS_FILE,
    REPORTS_DIR,
    SETTLEMENTS_FILE,
)
from scripts.engine.learning.engine import LearningEngine


def run_learning_checkpoint(
    engine: Any,
    report_path: str | Path,
) -> dict[str, Any]:
    """Evaluate settled predictions and persist only when a new 10-match batch exists."""
    report = engine.append_evaluation(only_new_batch=True)
    if not isinstance(report, dict):
        raise RuntimeError("LearningEngine checkpoint must return an object.")
    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    overall = report.get("overall") if isinstance(report.get("overall"), dict) else {}
    early = report.get("early_warning") if isinstance(report.get("early_warning"), dict) else {}
    calibration = report.get("calibration") if isinstance(report.get("calibration"), dict) else {}
    print(
        "V8_LEARNING_CHECKPOINT "
        + json.dumps(
            {
                "checkpoint_status": report.get("checkpoint_status"),
                "settled_prediction_count": report.get("settled_prediction_count"),
                "market_observation_count": report.get("market_observation_count"),
                "overall_brier": overall.get("brier"),
                "overall_log_loss": overall.get("log_loss"),
                "overall_accuracy": overall.get("accuracy"),
                "early_warning": early.get("metrics"),
                "calibration": calibration,
                "milestones": report.get("settled_prediction_milestones"),
            },
            ensure_ascii=False,
            sort_keys=True,
            allow_nan=False,
        )
    )
    return report


def main() -> int:
    engine = LearningEngine(
        PREDICTIONS_FILE,
        SETTLEMENTS_FILE,
        PERFORMANCE_HISTORY_FILE,
        MODEL_STATE_FILE,
        batch_size=10,
        minimum_holdout=30,
        minimum_improvement=0.005,
    )
    run_learning_checkpoint(engine, REPORTS_DIR / "learning_checkpoint_latest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
