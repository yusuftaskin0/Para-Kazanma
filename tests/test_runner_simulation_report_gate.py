from datetime import datetime, timezone

from scripts.engine.runner import V8DailyRunner
from scripts.engine.schemas import Fixture


REPORT_TIME = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
CAPTURED_AT = datetime(2026, 12, 23, 11, 59, tzinfo=timezone.utc)
KICKOFF = datetime(2026, 12, 23, 13, 0, tzinfo=timezone.utc)


def _report_item(*, stress=0.61, bootstrap=0.72, interval=(0.58, 0.82)):
    fixture = Fixture(
        "football", "Home FC", "Away FC", "Test League",
        KICKOFF, "SportScore", "fixture-123",
    )
    return {
        "fixture": fixture,
        "decision": "TAHMİN KAYDEDİLDİ",
        "quality": 95,
        "probabilities": {"home_win": 0.75, "draw": 0.15, "away_win": 0.10},
        "monte_carlo": {"probabilities": {"home_win": 0.75}},
        "stress_test": {"probabilities": {"home_win": stress}},
        "bootstrap": {
            "probabilities": {"home_win": bootstrap},
            "intervals_95": {"home_win": list(interval)} if interval is not None else {},
        },
        "bet_assessment": {
            "status": "VALUE_CANDIDATE_REVIEW",
            "probability_gate": "PASS",
            "market": "home_win",
            "probability": 0.75,
            "decimal_odds": 1.80,
            "edge": (0.75 - 1 / 1.80),
            "expected_value_per_unit": 0.35,
        },
        "odds_quotes": {"home_win": 1.80},
        "odds_captured_at": CAPTURED_AT.isoformat(),
        "odds_source": "iddaa.com:sportsbookv2",
        "odds_source_updated_at": CAPTURED_AT.isoformat(),
        "odds_source_timestamp_verified": True,
        "odds_source_timestamp_source": "HTTP Last-Modified",
        "odds_parity_verified": True,
        "odds_mbs_one_verified": True,
    }


def _render(item):
    return V8DailyRunner._statistical_report(
        [item], [], REPORT_TIME.isoformat(),
        minimum_data_quality=75,
        minimum_pick_probability=0.70,
        odds_available=True,
        odds_source="iddaa.com:sportsbookv2",
        odds_parity_verified=True,
    )


def test_report_does_not_label_candidate_when_stress_and_interval_fail():
    report = _render(_report_item(stress=0.61, interval=(0.58, 0.82)))
    assert "Bahis filtresi: SIMULATION_CONFIDENCE_BELOW_MINIMUM" in report
    assert "stres=61.0%" in report
    assert "bootstrap %95 aralığı=58.0%–82.0%" in report
    assert "Bahis filtresi: VALUE_CANDIDATE_REVIEW" not in report


def test_report_displays_source_update_time_separately_from_capture_time():
    item = _report_item(stress=0.73, bootstrap=0.74, interval=(0.71, 0.82))
    item["odds_source_updated_at"] = "2026-12-23T11:58:00+00:00"
    report = _render(item)
    assert "Oran kaynak güncelleme zamanı: 2026-12-23T11:58:00+00:00" in report
    assert "Oran yakalama zamanı: 2026-12-23T11:59:00+00:00" in report


def test_report_keeps_candidate_label_when_all_simulation_gates_pass():
    report = _render(_report_item(stress=0.73, bootstrap=0.74, interval=(0.71, 0.82)))
    assert "Bahis filtresi: VALUE_CANDIDATE_REVIEW" in report
    assert "SIMULATION_CONFIDENCE_BELOW_MINIMUM" not in report


def test_report_blocks_candidate_when_simulation_evidence_is_missing():
    report = _render(_report_item(stress=0.73, bootstrap=0.74, interval=None))
    assert "Bahis filtresi: SIMULATION_DATA_REQUIRED" in report
    assert "Bahis filtresi: VALUE_CANDIDATE_REVIEW" not in report

def test_report_distinguishes_full_depth_from_unpriced_screening_simulations():
    full = _report_item(stress=0.73, bootstrap=0.74, interval=(0.71, 0.82))
    full["simulation_profile"] = "FULL_DEPTH_FRESH_ODDS"
    full["simulation_run_counts"] = {
        "monte_carlo": 500_000,
        "stress": 250_000,
        "bootstrap": 50_000,
    }
    screening = _report_item(stress=0.73, bootstrap=0.74, interval=(0.71, 0.82))
    screening["simulation_profile"] = "SCREENING_NO_FRESH_ODDS"
    screening["simulation_run_counts"] = {
        "monte_carlo": 50_000,
        "stress": 25_000,
        "bootstrap": 5_000,
    }
    report = V8DailyRunner._statistical_report(
        [full, screening], [], REPORT_TIME.isoformat(),
        minimum_data_quality=75,
        minimum_pick_probability=0.70,
        odds_available=True,
        odds_source="iddaa.com:sportsbookv2",
        odds_parity_verified=True,
    )
    assert "Güncel ve kesin oranlı tam derinlikli maç: 1" in report
    assert "Oransız/eskimiş fiyatlı tarama simülasyonu: 1" in report
    assert "Gerçek Monte Carlo tekrar toplamı: 550,000" in report
    assert "Gerçek stres testi tekrar toplamı: 275,000" in report
    assert "Gerçek bootstrap tekrar toplamı: 55,000" in report
    assert "tarama simülasyonu bahis önerisi üretmek için kullanılamaz" in report

