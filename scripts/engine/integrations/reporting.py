"""Deterministic daily report composition; AI comments remain clearly separated."""
from __future__ import annotations
import json
from typing import Any


def build_daily_report(*, engine_version: str, generated_at: str,
                       football_fixtures: int, basketball_fixtures: int,
                       eligible: int, blocked_quality: int, analysis_errors: int,
                       saved_predictions: int, already_recorded_predictions: int = 0,
                       simulation_runs: dict[str, int] | None = None,
                       settlement_count: int = 0,
                       performance: dict[str, Any] | None = None,
                       ai_reviews: dict[str, Any] | None = None,
                       data_source_errors: list[str] | None = None,
                       settlement_diagnostics: dict[str, Any] | None = None,
                       minimum_data_quality: int = 75,
                       minimum_pick_probability: float = 0.70,
                       odds_snapshot_captured_at: str | None = None,
                       odds_source: str | None = None,
                       odds_parity_verified: bool | None = None,
                       analysis_error_details: list[dict[str, Any]] | None = None,
                       bet_status_counts: dict[str, int] | None = None,
                       bet_candidates: list[dict[str, Any]] | None = None,
                       include_ai_section: bool = True) -> str:
    lines = [
        f"# QUANTITATIVE RISK ENGINE V{engine_version}",
        "",
        f"- Oluşturulma zamanı: {generated_at}",
        f"- Futbol fikstürü: {football_fixtures}",
        f"- Basketbol fikstürü: {basketball_fixtures}",
        f"- Analize uygun maç: {eligible}",
        f"- Minimum veri kalitesi eşiği: {minimum_data_quality}/100",
        f"- Minimum model olasılığı eşiği: {minimum_pick_probability:.0%}",
        f"- Oran snapshot zamanı: {odds_snapshot_captured_at or 'YOK'}",
        f"- Oran verisi kaynağı: {odds_source or 'YOK'}",
        "- Spor fikstür/sonuç sağlayıcısı: Powered by SportScore — https://sportscore.com/",
        f"- iddaa.com fiyat paritesi: {'DOĞRULANDI — yalnızca birebir eşleşen MBS=1 etkinlikler için' if odds_parity_verified is True else 'DOĞRULANMADI — EV/value kapalı' if odds_parity_verified is False else 'UYGULANAMAZ'}",
        "- Maç bazlı ayrıntılı Python çıktısı: reports/v8_matches_latest.md",
        f"- Kalite nedeniyle engellenen: {blocked_quality}",
        f"- Analiz hatası: {analysis_errors}",
        f"- Yeni kaydedilen pre-match tahmin: {saved_predictions}",
        f"- Zaten kayıtlı olduğu için atlanan: {already_recorded_predictions}",
        "- Önceden kayıtlı maçlar çoğaltılmaz; yalnızca güncel birebir iddaa.com oranı varsa takım geçmişi/model/simülasyon yeniden çalıştırılır.",
        f"- Rapora dahil simülasyon kanıtı toplamı (önceden kayıtlı ve güncel kanıt; yeni çalıştırılan tekrar sayısı değildir): Monte Carlo={((simulation_runs or {}).get('monte_carlo', 0))}, "
        f"Stres testi={((simulation_runs or {}).get('stress_test', 0))}, "
        f"Bootstrap={((simulation_runs or {}).get('bootstrap', 0))}",
        f"- Bu çalıştırmada yeni sonuçlandırılan tahmin: {settlement_count}",
        "",
        "## Oynanabilir bahis adayı kontrolü",
    ]
    if bet_status_counts:
        total_assessments = sum(int(value) for value in bet_status_counts.values())
        lines.append(f"- Güncel oranla değerlendirilen yeni/mevcut kayıt: {total_assessments}")
        for status, count in sorted(bet_status_counts.items()):
            lines.append(f"- {status}: {count}")
    else:
        lines.append("- Bu çalıştırmada bahis değerlendirme kaydı bulunamadı.")
    if bet_candidates:
        lines.append(
            "- Adaylar yalnızca rapor üretildiği anda 15 dakikadan yeni fiyatla listelenir; "
            "kupon öncesi iddaa.com'da fiyat ve MBS yeniden doğrulanmalıdır:"
        )
        for candidate in bet_candidates[:10]:
            lines.append(
                f"- {candidate.get('sport')} | {candidate.get('home')} - {candidate.get('away')} | "
                f"{candidate.get('market')} | MBS={candidate.get('mbs', 1)} | "
                f"P={float(candidate.get('probability', 0.0)):.1%} | "
                f"oran={float(candidate.get('decimal_odds', 0.0)):.2f} | "
                f"EV/birim={float(candidate.get('expected_value_per_unit', 0.0)):.4f} | "
                f"MC={float(candidate.get('monte_carlo_probability', 0.0)):.1%} | "
                f"stres={float(candidate.get('stress_test_probability', 0.0)):.1%} | "
                f"bootstrap={float(candidate.get('bootstrap_probability', 0.0)):.1%} | "
                f"bootstrap %95 aralığı="
                f"{float(candidate.get('bootstrap_interval_95', [0.0, 0.0])[0]):.1%}–"
                f"{float(candidate.get('bootstrap_interval_95', [0.0, 0.0])[1]):.1%} | "
                f"kalite={candidate.get('data_quality')} | {candidate.get('kickoff')} | "
                f"oran yakalama={candidate.get('odds_captured_at')} | "
                f"son geçerlilik={candidate.get('odds_valid_until')}"
            )
    else:
        lines.append("- Bu çalıştırmada bütün kapıları geçen pozitif-EV bahis adayı yok; bahis önerilmiyor.")
    lines.extend([
        "",
        "## Veri kaynağı / sonuç doğrulama uyarıları",
    ])
    if data_source_errors:
        lines.extend(f"- {error}" for error in data_source_errors)
    else:
        lines.append("- Veri kaynağı uyarısı yok.")
    lines.extend([
        "",
        "## Sonuçlandırma kapsamı",
    ])
    if settlement_diagnostics:
        lines.extend([
            f"- Sonuç penceresi: {settlement_diagnostics.get('window_start')} → {settlement_diagnostics.get('window_end')}",
            f"- Sonuç akışından kabul edilen tamamlanmış kayıt: {settlement_diagnostics.get('accepted_finished_feed_results')}",
            f"- Doğrudan detay sorgularından eklenen tamamlanmış kayıt: {settlement_diagnostics.get('accepted_finished_detail_results')}",
            f"- Toplam kabul edilen tamamlanmış kayıt: {settlement_diagnostics.get('accepted_finished_results')}",
            f"- Yinelenen aynı-olay sonuç kayıtları: {settlement_diagnostics.get('duplicate_finished_result_event_records')}",
            f"- Sonuçlandırma doğrulama hatası: {settlement_diagnostics.get('settlement_validation_errors')}",
            f"- Bu çalıştırmada sonuçlandırılan tahmin: {settlement_diagnostics.get('settled_predictions')}",
            f"- Başlama zamanı geçmiş bekleyen tahmin: {settlement_diagnostics.get('pending_past_kickoff_predictions')}",
            f"- Sağlayıcıdan alınan ham kayıt: {settlement_diagnostics.get('provider_raw_records')}",
            f"- Tamamlanmış sonuç olarak kabul edilen: {settlement_diagnostics.get('accepted_finished_results')}",
            f"- Tahminle eşleşen maç: {settlement_diagnostics.get('matched_prediction_fixtures')}",
            f"- Eşleşmeyen tamamlanmış sonuç: {settlement_diagnostics.get('unmatched_finished_results')}",
            f"- Sonuç akışında bulunmayan geçmiş tahmin: {settlement_diagnostics.get('past_predictions_without_result')}",
            f"- Eşleştiği hâlde sonuçlandırılamayan tahmin: {settlement_diagnostics.get('matched_but_not_settled')}",
            f"- Henüz sonuçlandırılmamış geçmiş tahmin: {settlement_diagnostics.get('unsettled_past_predictions')}",
        ])
        for sport, stats in settlement_diagnostics.get("by_sport", {}).items():
            lines.extend(["", f"### {sport.title()}"])
            labels = (
                ("feed_status", "Sonuç akışı durumu"),
                ("pending_past_kickoff_predictions", "Başlamış bekleyen tahmin"),
                ("provider_raw_records", "Ham sonuç kaydı"),
                ("provider_relevant_records", "Bekleyen tahminlerle kesin eşleşen ham aday"),
                ("provider_irrelevant_records_skipped_before_identity_resolution", "Kimlik sorgusundan önce atlanan eşleşmeyen kayıt"),
                ("accepted_finished_feed_results", "Sonuç akışında kabul edilen tamamlanmış sonuç"),
                ("accepted_finished_detail_results", "Detay sorgusuyla eklenen tamamlanmış sonuç"),
                ("accepted_finished_results", "Toplam kabul edilen tamamlanmış sonuç"),
                ("duplicate_finished_result_event_records", "Aynı olaya ait yinelenen sonuç kaydı"),
                ("settlement_validation_errors", "Sonuçlandırma doğrulama hatası"),
                ("identity_matched_prediction_fixtures", "Sağlayıcı kimliğiyle eşleşen"),
                ("strict_event_fallback_fixtures", "Kesin maç alanlarıyla eşleşen"),
                ("strict_provider_slug_fallback_fixtures", "Sağlayıcı slug alanlarıyla eşleşen"),
                ("matched_prediction_fixtures", "Toplam eşleşen tahmin fikstürü"),
                ("unmatched_finished_results", "Eşleşmeyen tamamlanmış sonuç"),
                ("past_predictions_without_result", "Sonucu bulunmayan geçmiş tahmin"),
                ("matched_but_not_settled", "Eşleştiği hâlde sonuçlandırılamayan tahmin"),
                ("unsettled_past_predictions", "Henüz sonuçlandırılmamış geçmiş tahmin"),
                ("settled_predictions", "Bu sporda yeni sonuçlandırılan tahmin"),
                ("detail_lookup_attempted", "Detay araması denemesi"),
                ("detail_lookup_budget", "Çalıştırma başına ayrıntı API sorgu bütçesi"),
                ("detail_lookup_candidate_count", "Bu tur için seçilen ayrıntı sorgu adayı"),
                ("detail_lookup_rows_attempted", "Ayrıntı sorgusu denenen farklı maç"),
                ("detail_lookup_deferred_predictions", "Sonraki uzlaştırma turuna bırakılan tahmin"),
                ("detail_lookup_matched", "Detay aramasıyla doğrulanan"),
                ("detail_lookup_not_finished", "Tamamlanmamış/geçersiz detay yanıtı"),
                ("detail_lookup_mismatch", "Maç kimliği uyuşmazlığı"),
                ("detail_lookup_failed", "Detay isteği hatası"),
                ("detail_lookup_queue_exhausted", "İstek kuyruğu dolduğu için detay araması durduruldu"),
                ("detail_lookup_skipped_non_sportscore_predictions", "SportScore dışı kaynak kimliği nedeniyle detay sorgusu atlandı"),
            )
            for key, label in labels:
                value = stats.get(key)
                if value is not None:
                    lines.append(f"- {label}: {value}")
            for key, label in (
                ("detail_lookup_samples", "Detay araması örneği"),
                ("pending_prediction_samples", "Bekleyen tahmin örneği"),
                ("unmatched_result_samples", "Eşleşmeyen sonuç örneği"),
            ):
                for sample in stats.get(key, [])[:5]:
                    safe_sample = json.dumps(sample, ensure_ascii=False, sort_keys=True)
                    lines.append(f"- {label}: {safe_sample}")
    else:
        lines.append("- Sonuçlandırma teşhis verisi mevcut değil.")
    if analysis_error_details:
        lines.extend(["", "## Analiz hatası ayrıntıları"])
        for item in analysis_error_details[:12]:
            sport = item.get("sport", "unknown")
            fixture = item.get("fixture", "unknown fixture")
            reason = item.get("reason", "unknown error")
            lines.append(f"- {sport} | {fixture}: {reason}")

    lines.extend([
        "",
        "## Performans değerlendirmesi",
    ])
    if performance:
        overall = performance.get("overall", {})
        lines.extend([
            f"- Toplam sonuçlandırılmış tahmin: {performance.get('settled_prediction_count', 0)}",
            f"- Pazar gözlemi: {performance.get('market_observation_count', 0)}",
            f"- Brier: {overall.get('brier')}",
            f"- Log-loss: {overall.get('log_loss')}",
            f"- 0.5 eşiğinde ikili pazar sınıflandırma doğruluğu: {overall.get('accuracy')}",
            "- Not: Aynı karşılaşmanın farklı pazarları ilişkili olabilir; pazar gözlemi sayısı bağımsız maç sayısı değildir.",
        ])
        match_results = performance.get("match_result_performance", {})
        match_results_by_sport = (
            match_results.get("by_sport", {})
            if isinstance(match_results, dict) else {}
        )
        lines.extend(["", "### Tekil maç sonucu tahmin başarısı"])
        if match_results_by_sport:
            for sport, stats in sorted(match_results_by_sport.items()):
                lines.append(
                    f"- {sport.title()}: maç={stats.get('unique_match_count', 0)} | "
                    f"kazanan yönü doğruluğu={stats.get('accuracy')} | "
                    f"çok sınıflı Brier={stats.get('multiclass_brier')} | "
                    f"log-loss={stats.get('log_loss')}"
                )
                high = stats.get("at_least_70_percent", {})
                lines.append(
                    f"  - En az %70 en yüksek olasılık: maç={high.get('unique_match_count', 0)} | "
                    f"doğruluk={high.get('accuracy')} | ortalama güven={high.get('mean_top_probability')}"
                )
                for band in stats.get("confidence_bands", []):
                    if band.get("unique_match_count", 0):
                        lines.append(
                            f"  - Güven bandı {float(band.get('lower', 0)):.0%}–"
                            f"{float(band.get('upper', 0)):.0%}: "
                            f"{band.get('unique_match_count')} maç | "
                            f"doğruluk={band.get('accuracy')} | "
                            f"ortalama güven={band.get('mean_top_probability')}"
                        )
        else:
            lines.append("- Yeterli ve eksiksiz 1X2/kazanan sonucu gözlemi henüz yok.")
        lines.append(
            "- Bu bölüm tekil maç sonucu tahminlerini ölçer; pazar satırları ve gerçek nitelikli bahis ROI'siyle karıştırılmamalıdır."
        )
        retention = performance.get("grouped_metric_retention", {})
        if retention:
            lines.append(
                f"- Lig/pazar ayrıntısı: {retention.get('stored_groups', 0)}/"
                f"{retention.get('total_groups', 0)} grup arşivlendi; "
                f"{retention.get('suppressed_low_sample_groups', 0)} grup "
                f"{retention.get('minimum_observations_per_group', 5)} gözlemin altında olduğu için ayrıntısız bırakıldı."
            )
        checkpoint_status = performance.get("checkpoint_status")
        if checkpoint_status:
            lines.append(f"- Öğrenme kontrol noktası: {checkpoint_status}")
        warning = performance.get("early_warning", {})
        lines.append(f"- 10 tahminlik erken uyarı penceresi hazır: {warning.get('ready', False)}")
        calibration = performance.get("calibration", {})
        if isinstance(calibration, dict):
            lines.append(
                f"- Aktif doğrulanmış pazar kalibratörü: {calibration.get('active_calibrators', 0)}"
            )
            lines.append(
                f"- Bu kontrol noktasında doğrulanarak terfi eden kalibratör: {calibration.get('promoted_this_checkpoint', 0)}"
            )
            if calibration.get("promoted_markets"):
                lines.append(
                    "- Kalibre edilen pazarlar: " + ", ".join(calibration["promoted_markets"])
                )
            lines.append(
                "- Kalibrasyon şartı: en az 30 eğitim + 30 kronolojik holdout maçı ve holdout log-loss iyileşmesi en az 0.005."
            )
        milestones = performance.get("settled_prediction_milestones", [])
        if milestones:
            lines.extend(["", "### 30/50/75/100 sonuçlandırılmış maç kontrol noktaları"])
            for milestone in milestones:
                target = milestone.get("target_predictions")
                if milestone.get("ready") and isinstance(milestone.get("metrics"), dict):
                    metrics = milestone["metrics"]
                    lines.append(
                        f"- {target} maç: Brier={metrics.get('brier')} | "
                        f"log-loss={metrics.get('log_loss')} | doğruluk={metrics.get('accuracy')} "
                        f"| pazar gözlemi={milestone.get('market_observations')}"
                    )
                else:
                    lines.append(
                        f"- {target} maç: BEKLENİYOR "
                        f"({performance.get('settled_prediction_count', 0)}/{target})"
                    )
        recommendation = performance.get("qualified_recommendation_performance", {})
        if recommendation:
            hit_rate = recommendation.get("hit_rate")
            roi = recommendation.get("roi")
            lines.extend([
                "",
                "### Yalnızca tüm güvenlik kapılarını geçen bahis önerileri",
                f"- Nitelikli öneri sayısı: {recommendation.get('qualified_recommendations', 0)}",
                f"- Sonucu doğrulanmış nitelikli öneri: {recommendation.get('settled_qualified_recommendations', 0)}",
                f"- Sonuç bekleyen nitelikli öneri: {recommendation.get('pending_qualified_recommendations', 0)}",
                f"- Kazanma oranı: {f'{hit_rate:.1%}' if isinstance(hit_rate, (int, float)) else 'HESAPLANAMADI'}",
                f"- Kazanç/kayıp: {recommendation.get('wins', 0)}/{recommendation.get('losses', 0)}",
                f"- 1 birim sabit bahis varsayımıyla net birim: {recommendation.get('net_units') if recommendation.get('net_units') is not None else 'HESAPLANAMADI'}",
                f"- ROI: {f'{roi:.1%}' if isinstance(roi, (int, float)) else 'HESAPLANAMADI'}",
                f"- Ölçüm kuralı: {recommendation.get('definition', '')}",
                f"- Not: {recommendation.get('note', '')}",
            ])
    else:
        lines.append("- Performans verisi henüz mevcut değil.")
    if include_ai_section:
        lines.extend(["", "## AI yorumları (istatistiksel doğrulama değildir)"])
        for provider in ("gemini",):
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
    lines.extend([""])
    if include_ai_section:
        lines.append("> Gemini yorumu Python hesaplamalarının veya bağımsız veri doğrulamasının yerine geçmez.")
    else:
        lines.append("> Bu bölüm yalnızca deterministik Python çıktısını içerir; AI sağlayıcı durumu henüz raporlanmamıştır.")
    lines.extend([
        "> Doğrudan iddaa.com oranı veya iddaa.com fiyat paritesi doğrulanmadıysa EV/value hesaplanmaz.",
        "> Tahmin olasılığı kazanç garantisi değildir.",
    ])
    return "\n".join(lines).rstrip() + "\n"
