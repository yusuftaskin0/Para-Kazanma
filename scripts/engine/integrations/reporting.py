"""Deterministic daily report composition; AI comments remain clearly separated."""
from __future__ import annotations
from typing import Any


def build_daily_report(*, engine_version: str, generated_at: str,
                       football_fixtures: int, basketball_fixtures: int,
                       eligible: int, blocked_quality: int, analysis_errors: int,
                       saved_predictions: int, settlement_count: int = 0,
                       performance: dict[str, Any] | None = None,
                       ai_reviews: dict[str, Any] | None = None,
                       data_source_errors: list[str] | None = None) -> str:
    lines = [
        f"# QUANTITATIVE RISK ENGINE V{engine_version}",
        "",
        f"- Oluşturulma zamanı: {generated_at}",
        f"- Futbol fikstürü: {football_fixtures}",
        f"- Basketbol fikstürü: {basketball_fixtures}",
        f"- Analize uygun maç: {eligible}",
        f"- Kalite nedeniyle engellenen: {blocked_quality}",
        f"- Analiz hatası: {analysis_errors}",
        f"- Kaydedilen pre-match tahmin: {saved_predictions}",
        f"- Sonuçlandırılan tahmin: {settlement_count}",
        "",
        "## Veri kaynağı / sonuç doğrulama uyarıları",
    ]
    if data_source_errors:
        lines.extend(f"- {error}" for error in data_source_errors)
    else:
        lines.append("- Veri kaynağı uyarısı yok.")
    lines.extend([
        "",
        "## Performans değerlendirmesi",
    ])
    if performance:
        overall = performance.get("overall", {})
        lines.extend([
            f"- Sonuçlandırılmış tahmin sayısı: {performance.get('settled_prediction_count', 0)}",
            f"- Pazar gözlemi: {performance.get('market_observation_count', 0)}",
            f"- Brier: {overall.get('brier')}",
            f"- Log-loss: {overall.get('log_loss')}",
            f"- Eşik 0.5 sınıflandırma doğruluğu: {overall.get('accuracy')}",
        ])
        warning = performance.get("early_warning", {})
        lines.append(f"- 10 tahminlik erken uyarı penceresi hazır: {warning.get('ready', False)}")
    else:
        lines.append("- Performans verisi henüz mevcut değil.")
    lines.extend(["", "## AI yorumları (istatistiksel doğrulama değildir)"])
    for provider in ("gemini", "openrouter"):
        item = (ai_reviews or {}).get(provider)
        if item is None:
            lines.append(f"### {provider.title()}\n- Durum: NOT_RUN")
            continue
        status = getattr(item, "status", "UNKNOWN")
        error = getattr(item, "error_code", None)
        lines.append(f"### {provider.title()}\n- Durum: {status}")
        if error:
            lines.append(f"- Hata kodu: {error}")
        body = getattr(item, "text", None)
        if body:
            lines.extend(["", body])
    lines.extend([
        "",
        "> AI yorumları Python hesaplamalarının yerine geçmez; iki sağlayıcının aynı görüşte olması bağımsız doğrulama değildir.",
        "> Misli oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.",
        "> Tahmin olasılığı kazanç garantisi değildir.",
    ])
    return "\n".join(lines).rstrip() + "\n"
