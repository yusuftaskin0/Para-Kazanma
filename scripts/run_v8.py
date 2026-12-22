"""Command-line entry point for the modular V8.0 engine."""
from __future__ import annotations

import faulthandler
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.engine.runner import V8DailyRunner


def main() -> int:
    # If an external provider, simulation, or persistence step stops making
    # progress, periodic stack dumps show the exact blocking Python frame.
    faulthandler.enable()
    faulthandler.dump_traceback_later(600, repeat=True)
    try:
        result = V8DailyRunner().run()
        print("QUANTITATIVE RISK ENGINE V8.0")
        print(f"Durum: {result['status']}")
        print(f"Fikstürler: {result['fixtures']}")
        print(f"Kalite nedeniyle engellenen: {result['blocked_quality']}")
        print(f"Analiz hataları: {result['analysis_errors']}")
        print(f"Kaydedilen tahmin: {result['saved_predictions']}")
        telegram = result.get("integration", {}).get("telegram")
        print(f"Telegram: {getattr(telegram, 'status', 'UNKNOWN')}")
        return 0
    except KeyboardInterrupt:
        print("İşlem kullanıcı tarafından durduruldu.")
        return 130
    except Exception as exc:
        print(f"V8.0 kritik hata: {type(exc).__name__}: {str(exc)[:400]}")
        return 1
    finally:
        faulthandler.cancel_dump_traceback_later()


if __name__ == "__main__":
    raise SystemExit(main())
