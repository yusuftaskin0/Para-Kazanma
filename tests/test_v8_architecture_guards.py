"""Architecture regression guards for the V8-only production candidate."""
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def test_v8_has_one_shared_75_point_quality_gate():
    config = read("scripts/engine/config.py")
    model = read("scripts/engine/models/common.py")
    simulation = read("scripts/engine/simulation/common.py")

    assert "DEFAULT_MIN_DATA_QUALITY = 75" in config
    assert "DEFAULT_MIN_DATA_QUALITY" in model
    assert "DEFAULT_MIN_DATA_QUALITY" in simulation

    engine_sources = list((ROOT / "scripts" / "engine").rglob("*.py"))
    forbidden_gates = (
        re.compile(r"(?:quality\.score|data_quality_score)\s*<\s*80\b"),
        re.compile(r"(?:quality\.score|data_quality_score)\s*<\s*=\s*79\b"),
    )
    for path in engine_sources:
        source = path.read_text(encoding="utf-8")
        for pattern in forbidden_gates:
            assert not pattern.search(source), (
                f"Stale 80-point quality gate found in {path.relative_to(ROOT)}"
            )


def test_openrouter_is_absent_from_v8_runtime_path_only():
    runtime_paths = (
        "scripts/engine/config.py",
        "scripts/engine/integrations/__init__.py",
        "scripts/engine/integrations/ai.py",
        "scripts/engine/integrations/pipeline.py",
        "scripts/engine/integrations/reporting.py",
        "scripts/engine/runner.py",
        ".github/workflows/v8-manual-analysis.yml",
    )
    for relative_path in runtime_paths:
        assert "openrouter" not in read(relative_path).casefold(), (
            f"OpenRouter dependency reintroduced into V8: {relative_path}"
        )


def test_duplicate_event_guard_runs_before_simulation():
    runner = read("scripts/engine/runner.py")
    predictions = read("scripts/engine/storage/predictions.py")

    duplicate_check = runner.index(
        "if identity_key in existing_identity_keys or event_key in existing_event_keys:"
    )
    simulation_call = runner.index("simulation = simulator.run(", duplicate_check)
    assert duplicate_check < simulation_call
    assert "existing_prediction_keys" in runner
    assert "event_key_for_fixture" in predictions
    assert "farklı sağlayıcı kimliği" in predictions


def test_reconciliation_report_separates_feed_and_detail_counts():
    settlement_source = read("scripts/engine/storage/settlements.py")
    reporting_source = read("scripts/engine/integrations/reporting.py")

    for key in (
        "accepted_finished_feed_results",
        "accepted_finished_detail_results",
        "accepted_finished_results",
        "duplicate_finished_result_event_records",
        "settlement_validation_errors",
    ):
        assert key in settlement_source
        assert key in reporting_source

    assert "Bu çalıştırmada yeni sonuçlandırılan tahmin" in reporting_source
    assert "Toplam sonuçlandırılmış tahmin" in reporting_source


def test_dino_prices_are_recorded_but_ev_is_blocked_until_parity_is_verified():
    dino = read("scripts/engine/data/dino_markets.py")
    runner = read("scripts/engine/runner.py")
    storage = read("scripts/engine/storage/predictions.py")
    config = read("scripts/engine/config.py")
    assert 'source="dino.markets:iddaa_tr"' in dino
    assert "parity_verified: bool = False" in dino
    assert "IDDAA_DINO_PARITY_VERIFIED" in config
    assert "ODDS_SOURCE_PARITY_UNVERIFIED" in storage
    assert "parity_verified=self.config.dino_iddaa_parity_verified" in runner



def test_v8_live_workflow_has_a_bounded_runtime_and_serialized_state_writer():
    workflow = read(".github/workflows/v8-manual-analysis.yml")
    cli = read("scripts/run_v8.py")
    runner = read("scripts/engine/runner.py")

    assert "timeout-minutes: 60" in workflow
    assert "timeout --signal=TERM --kill-after=30s 45m python scripts/run_v8.py" in workflow
    assert "\nconcurrency:\n  group: quantitative-risk-engine-v8-manual\n  cancel-in-progress: true\n\njobs:" in workflow
    assert "    concurrency:" not in workflow
    assert "provider-contract-probe:" not in workflow
    assert "faulthandler.dump_traceback_later(180, repeat=True)" in cli
    assert "[V8_PROGRESS]" in runner
