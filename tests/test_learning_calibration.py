from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from scripts.engine.learning.calibration import (
    apply_temperature,
    calibrate_market_probabilities,
    fit_market_calibrators,
)
from scripts.engine.learning.engine import LearningEngine


def _observations(*, probability: float = 0.8, positives_per_30: int = 18, count: int = 60):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = []
    for index in range(count):
        within_block = index % 30
        outcome = int(within_block < positives_per_30)
        rows.append({
            "prediction_id": f"prediction-{index}",
            "fixture_identity": f"sportscore:football:fixture-{index}",
            "recorded_at": (start + timedelta(days=index)).isoformat(),
            "sport": "football",
            "competition": "Test League",
            "market": "home_win",
            "model_version": "football-poisson-1.0",
            "probability": probability,
            "outcome": outcome,
        })
    return rows


def test_calibrator_promotes_only_after_chronological_holdout_improves():
    promoted, diagnostics = fit_market_calibrators(_observations())

    key = "football-poisson-1.0|home_win"
    assert key in promoted
    row = next(item for item in diagnostics if item["key"] == key)
    assert row["status"] == "PROMOTED"
    assert row["train_events"] == 30
    assert row["holdout_events"] == 30
    assert row["holdout_improvement"] >= 0.005
    assert promoted[key]["temperature"] > 1.0


def test_calibrator_does_not_train_with_fewer_than_thirty_holdout_events():
    promoted, diagnostics = fit_market_calibrators(_observations(count=59))

    assert promoted == {}
    assert diagnostics[0]["status"] == "INSUFFICIENT_HISTORY"
    assert diagnostics[0]["required_events"] == 60


def test_calibrator_does_not_promote_when_holdout_does_not_improve():
    rows = _observations(probability=0.6, positives_per_30=18)
    promoted, diagnostics = fit_market_calibrators(rows)

    assert promoted == {}
    assert diagnostics[0]["status"] == "NO_VALIDATED_IMPROVEMENT"


def test_temperature_scaling_is_finite_at_probability_boundaries():
    assert 0.0 <= apply_temperature(0.0, 2.0) <= 1.0
    assert 0.0 <= apply_temperature(1.0, 2.0) <= 1.0
    assert apply_temperature(0.8, 2.0) < 0.8


def test_calibration_preserves_match_result_and_complementary_market_invariants():
    version = "football-poisson-1.0"
    active = {
        f"{version}|home_win": {"temperature": 1.5},
        f"{version}|draw": {"temperature": 1.2},
        f"{version}|away_win": {"temperature": 1.3},
        f"{version}|btts_yes": {"temperature": 1.4},
        f"{version}|over_2_5": {"temperature": 1.6},
    }
    original = {
        "home_win": 0.72,
        "draw": 0.16,
        "away_win": 0.12,
        "double_chance_1x": 0.88,
        "double_chance_x2": 0.28,
        "double_chance_12": 0.84,
        "btts_yes": 0.70,
        "btts_no": 0.30,
        "over_2_5": 0.65,
        "under_2_5": 0.35,
    }

    calibrated, applied = calibrate_market_probabilities(
        original, model_version=version, active_calibrators=active
    )

    assert set(applied) == {"away_win", "btts_yes", "draw", "home_win", "over_2_5"}
    assert abs(
        calibrated["home_win"] + calibrated["draw"] + calibrated["away_win"] - 1.0
    ) < 1e-12
    assert abs(
        calibrated["double_chance_1x"] - calibrated["home_win"] - calibrated["draw"]
    ) < 1e-12
    assert calibrated["btts_no"] == 1.0 - calibrated["btts_yes"]
    assert calibrated["under_2_5"] == 1.0 - calibrated["over_2_5"]


def test_basketball_binary_calibration_recomputes_the_opposite_winner(tmp_path):
    version = "basketball-normal-1.0"
    calibrated, applied = calibrate_market_probabilities(
        {"home_win": 0.8, "away_win": 0.2},
        model_version=version,
        active_calibrators={f"{version}|home_win": {"temperature": 2.0}},
    )
    assert applied == ["home_win"]
    assert abs(calibrated["home_win"] + calibrated["away_win"] - 1.0) < 1e-12
    assert calibrated["away_win"] == 1.0 - calibrated["home_win"]


def test_learning_checkpoint_is_written_once_per_new_ten_settled_fixtures(tmp_path):
    predictions_path = tmp_path / "predictions.jsonl"
    settlements_path = tmp_path / "settlements.jsonl"
    history_path = tmp_path / "performance_history.jsonl"
    state_path = tmp_path / "model_state.json"
    engine = LearningEngine(
        predictions_path, settlements_path, history_path, state_path
    )

    def append_fixture(index: int):
        identity = f"sportscore:football:fixture-{index}"
        kickoff = datetime(2026, 1, 2, tzinfo=timezone.utc) + timedelta(days=index)
        recorded = kickoff - timedelta(hours=5)
        prediction = {
            "prediction_id": f"prediction-{index}",
            "fixture_identity": identity,
            "status": "PENDING",
            "sport": "football",
            "home_name": f"Home {index}",
            "away_name": f"Away {index}",
            "competition": "Test League",
            "kickoff": kickoff.isoformat(),
            "recorded_at": recorded.isoformat(),
            "profile": "default",
            "model_version": "football-poisson-1.0",
            "probabilities": {"home_win": 0.8},
        }
        settlement = {
            "prediction_id": prediction["prediction_id"],
            "fixture_identity": identity,
            "sport": "football",
            "status": "SETTLED",
            "settled_at": (kickoff + timedelta(hours=2)).isoformat(),
            "actual_outcomes": {"home_win": int(index % 5 < 3)},
        }
        with predictions_path.open("a", encoding="utf-8") as output:
            output.write(json.dumps(prediction) + "\n")
        with settlements_path.open("a", encoding="utf-8") as output:
            output.write(json.dumps(settlement) + "\n")

    for index in range(10):
        append_fixture(index)
    first = engine.append_evaluation(only_new_batch=True)
    assert first["checkpoint_status"] == "RECORDED"
    assert first["settled_prediction_count"] == 10
    assert first["early_warning"]["ready"] is True
    assert len(history_path.read_text(encoding="utf-8").splitlines()) == 1

    repeated = engine.append_evaluation(only_new_batch=True)
    assert repeated["checkpoint_status"] == "NO_NEW_SETTLED_BATCH"
    assert len(history_path.read_text(encoding="utf-8").splitlines()) == 1

    for index in range(10, 20):
        append_fixture(index)
    second = engine.append_evaluation(only_new_batch=True)
    assert second["checkpoint_status"] == "RECORDED"
    assert second["settled_prediction_count"] == 20
    assert len(history_path.read_text(encoding="utf-8").splitlines()) == 2


def test_checkpoint_promotes_calibrator_into_model_state_only_after_holdout_validation(tmp_path):
    predictions_path = tmp_path / "predictions.jsonl"
    settlements_path = tmp_path / "settlements.jsonl"
    engine = LearningEngine(
        predictions_path,
        settlements_path,
        tmp_path / "history.jsonl",
        tmp_path / "model_state.json",
    )
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    with predictions_path.open("w", encoding="utf-8") as predictions, settlements_path.open("w", encoding="utf-8") as settlements:
        for index in range(60):
            kickoff = start + timedelta(days=index + 2)
            prediction_id = f"prediction-{index}"
            identity = f"sportscore:football:fixture-{index}"
            prediction = {
                "prediction_id": prediction_id,
                "fixture_identity": identity,
                "status": "PENDING",
                "sport": "football",
                "home_name": f"Home {index}",
                "away_name": f"Away {index}",
                "competition": "Test League",
                "kickoff": kickoff.isoformat(),
                "recorded_at": (kickoff - timedelta(hours=4)).isoformat(),
                "profile": "default",
                "model_version": "football-poisson-1.0",
                "probabilities": {"home_win": 0.8},
            }
            settlement = {
                "prediction_id": prediction_id,
                "fixture_identity": identity,
                "sport": "football",
                "status": "SETTLED",
                "settled_at": (kickoff + timedelta(hours=2)).isoformat(),
                "actual_outcomes": {"home_win": int(index % 30 < 18)},
            }
            predictions.write(json.dumps(prediction) + "\n")
            settlements.write(json.dumps(settlement) + "\n")

    report = engine.append_evaluation(only_new_batch=True)
    state = json.loads((tmp_path / "model_state.json").read_text(encoding="utf-8"))
    key = "football-poisson-1.0|home_win"

    assert report["checkpoint_status"] == "RECORDED"
    assert key in state["active_calibrators"]
    assert state["active_calibrators"][key]["holdout_improvement"] >= 0.005



def test_evaluation_exposes_30_50_75_100_unique_settled_prediction_milestones(tmp_path):
    engine = LearningEngine(
        tmp_path / "predictions.jsonl",
        tmp_path / "settlements.jsonl",
        tmp_path / "history.jsonl",
        tmp_path / "model_state.json",
    )
    observations = [
        {
            "prediction_id": f"prediction-{index}",
            "fixture_identity": f"sportscore:football:fixture-{index}",
            "sport": "football",
            "competition": "Test League",
            "market": "home_win",
            "model_version": "football-poisson-1.0",
            "probability": 0.7,
            "outcome": index % 2,
        }
        for index in range(60)
    ]
    engine.observations = lambda: observations
    report = engine.evaluate()

    milestones = {row["target_predictions"]: row for row in report["settled_prediction_milestones"]}
    assert report["settled_prediction_count"] == 60
    assert milestones[30]["ready"] is True
    assert milestones[50]["ready"] is True
    assert milestones[75]["ready"] is False
    assert milestones[100]["ready"] is False
    assert milestones[30]["metrics"]["brier"] is not None
    assert "benzersiz sonuçlandırılmış maç" in report["milestone_note"]
