"""Architecture regression guards for the V8-only production candidate."""
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def test_v8_has_one_shared_75_point_quality_gate():
    config = read("scripts/engine/config.py")
    quality = read("scripts/engine/data/quality.py")
    schema = read("scripts/engine/schemas.py")
    predictions = read("scripts/engine/storage/predictions.py")
    model = read("scripts/engine/models/common.py")
    simulation = read("scripts/engine/simulation/common.py")
    workflow = read(".github/workflows/v8-manual-analysis.yml")

    assert "DEFAULT_MIN_DATA_QUALITY = 75" in config
    assert "DEFAULT_MIN_DATA_QUALITY" in model
    assert "DEFAULT_MIN_DATA_QUALITY" in simulation
    assert "75 <= minimum_score <= 100" in quality
    assert "self.score < 75" in schema
    assert "quality.score < 75" in predictions
    assert 'ENGINE_MIN_DATA_QUALITY: "75"' in workflow

    engine_sources = list((ROOT / "scripts" / "engine").rglob("*.py"))
    for path in engine_sources:
        source = path.read_text(encoding="utf-8")
        assert not re.search(r"(?:quality\.score|data_quality_score)\s*<\s*80\b", source), (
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

    duplicate_check = runner.index("is_existing_prediction = (")
    missing_price_gate = runner.index(
        "if is_existing_prediction and not existing_live_odds:", duplicate_check
    )
    history_request = runner.index("home_rows = load_history(", missing_price_gate)
    simulation_call = runner.index("simulation = simulator.run(", history_request)

    assert duplicate_check < missing_price_gate < history_request < simulation_call
    assert '"status": "ODDS_REQUIRED"' in runner
    assert "MEVCUT TAHMİN GÜNCEL VERİ VE ORANLA YENİDEN ANALİZ EDİLDİ" in runner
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


def test_v8_uses_direct_iddaa_com_feed_and_supports_mbs_one_and_two():
    direct = read("scripts/engine/data/iddaa_com.py")
    runner = read("scripts/engine/runner.py")
    storage = read("scripts/engine/storage/predictions.py")
    config = read("scripts/engine/config.py")
    workflow = read(".github/workflows/v8-manual-analysis.yml")
    assert 'https://sportsbookv2.iddaa.com/sportsbook' in direct
    assert 'source="iddaa.com:sportsbookv2"' in direct
    assert 'mbs not in {1, 2}' in direct
    assert 'parity_verified=True' in direct
    assert "IddaaComOddsProvider" in runner
    assert "DinoIddaaOddsProvider" not in runner
    assert "IDDAA_COM_LEAGUE_MAP_JSON" in config
    assert "IDDAA_COM_TEAM_MAP_JSON" in config
    assert "IDDAA_COM_LEAGUE_MAP_JSON" in workflow
    assert "IDDAA_COM_TEAM_MAP_JSON" in workflow
    assert "parse_team_map" in direct
    assert "ODDS_SOURCE_PARITY_UNVERIFIED" in storage



def test_v8_live_workflow_has_a_bounded_runtime_and_serialized_state_writer():
    workflow = read(".github/workflows/v8-manual-analysis.yml")
    cli = read("scripts/run_v8.py")
    runner = read("scripts/engine/runner.py")

    assert "timeout-minutes: 60" in workflow
    assert "timeout --signal=TERM --kill-after=30s 45m python scripts/run_v8.py" in workflow
    assert "\nconcurrency:\n  group: sportscore-provider-api\n  cancel-in-progress: false\n\njobs:" in workflow
    assert "cancel-in-progress: true" not in workflow
    pending = read(".github/workflows/v8-pending-settlement-probe.yml")
    contract = read(".github/workflows/sportscore-contract-probe.yml")
    assert "group: sportscore-provider-api" in pending
    assert "group: sportscore-provider-api" in contract
    assert "    concurrency:" not in workflow
    assert "provider-contract-probe:" not in workflow
    assert "faulthandler.dump_traceback_later(600, repeat=True)" in cli
    assert "[V8_PROGRESS]" in runner
