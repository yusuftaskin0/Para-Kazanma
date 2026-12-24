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
                       include_ai_section: bool = True,
                       match_research_summary: dict[str, Any] | None = None) -> str:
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
    if match_research_summary is not None:
        research = match_research_summary
        lines.extend([
            "",
            "## Gemini Google Search maç araştırması",
            f"- Araştırma durumu: {research.get('status', 'UNKNOWN')}",
            f"- Benzersiz fikstür: {research.get('fixtures_total', 0)}",
            f"- 6 saatlik kaynaklı önbellekten kullanılan: {research.get('fixtures_cached_fresh', 0)}",
            f"- Gemini aramasına gönderilen: {research.get('fixtures_submitted_to_search', 0)}",
            f"- Maç bazında kaynakla doğrulanan: {research.get('fixtures_with_cited_sources', 0)}",
            f"- Maç bazında kaynak bulunamayan: {research.get('fixtures_without_citations', 0)}",
            f"- İşlenmeyen (bütçe/sağlayıcı): {research.get('fixtures_not_processed', 0)}",
            f"- Gemini isteği: {research.get('requests_attempted', 0)} / en fazla {research.get('max_requests_per_run', 0)}",
            f"- Google Search sorgusu (Google tarafından döndürülen): {research.get('search_queries_count', 0)}",
            f"- Sağlayıcı hatası: {research.get('provider_errors', 0)}",
            f"- Kota / bekleme nedeni: {research.get('provider_cooldown_reason') or 'Yok'}",
            f"- Yeniden deneme zamanı (UTC): {research.get('provider_cooldown_until_utc') or 'Belirtilmedi'}",
            "- Kaynaklı araştırma raporu: reports/v8_match_research_latest.html",
            "- Araştırma JSON verisi: reports/v8_match_research_latest.json",
            "- Araştırma içeriği bağlam amaçlıdır; Python model olasılıklarını, oranları, EV'yi, simülasyonları veya bahis kapılarını değiştirmez.",
        ])
        if research.get("grounding_cost_note"):
            lines.append(f"- Maliyet notu: {research['grounding_cost_note']}")
        for code, count in sorted((research.get("provider_error_codes") or {}).items()):
            lines.append(f"- Gemini hata kodu {code}: {count}")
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
        result_window = settlement_diagnostics.get("result_reconciliation_window")
        if isinstance(result_window, dict):
            lines.extend([
                "",
                "### Geriye dönük sonuç tarama penceresi",
                f"- İstek penceresi: {result_window.get('requested_start')} → {result_window.get('requested_end')}",
                f"- Etkin tarama penceresi: {result_window.get('effective_start')} → {result_window.get('effective_end')}",
                f"- Pencere sınırı: {result_window.get('max_days')} gün",
                f"- En eski bekleyen maç: {result_window.get('earliest_pending_kickoff_date')}",
                f"- 90 günlük sınır dışında kalan bekleyen tahmin: {result_window.get('pending_older_than_window')}",
                f"- Her spor için tarih sorgu bütçesi: {result_window.get('date_batch_limit_per_sport')}",
                f"- Her turda öncelikli tutulan son gün: {result_window.get('date_batches_keep_latest_days')}",
            ])
        for provider, stats in settlement_diagnostics.get("secondary_providers", {}).items():
            lines.extend([
                "",
                f"### İkincil sonuç kaynağı: {provider}",
                f"- Kaynak durumu: {stats.get('status', 'UNKNOWN')}",
                f"- Bağlantılı bekleyen tahmin: {stats.get('eligible_linked_predictions', 0)}",
                f"- Sonuç API isteği: {stats.get('result_requests', 0)}",
                f"- Ham sonuç kaydı: {stats.get('provider_raw_records', 0)}",
                f"- Kesin olay kimliğiyle eşleşen tamamlanmış sonuç: {stats.get('accepted_finished_results', 0)}",
                f"- Sonuçlandırılan tahmin: {stats.get('settled_predictions', 0)}",
                f"- Tamamlanmamış olay: {stats.get('not_finished_events', 0)}",
                f"- Geçersiz skor: {stats.get('invalid_score_events', 0)}",
                f"- Belirsiz olay kimliği: {stats.get('ambiguous_event_ids', 0)}",
            ])
            for sport in ("football", "basketball"):
                candidates = (stats.get("result_date_candidates_by_sport") or {}).get(sport)
                if candidates is not None:
                    selected = (stats.get("result_dates_selected_by_sport") or {}).get(sport, 0)
                    deferred = (stats.get("result_dates_deferred_by_sport") or {}).get(sport, 0)
                    lines.append(
                        f"- {sport.title()} tarih sorgusu: {selected}/{candidates}; "
                        f"sonraki tura bırakılan: {deferred}"
                    )
            for error in stats.get("result_request_errors", [])[:5]:
                lines.append(f"- Sağlayıcı hatası: {error}")
            if stats.get("error"):
                lines.append(f"- Sağlayıcı hatası: {stats.get('error')}")
        for sport, stats in settlement_diagnostics.get("by_sport", {}).items():
            lines.extend(["", f"### {sport.title()}"])
            labels = (
                ("feed_status", "Sonuç akışı durumu"),
                ("pending_past_kickoff_predictions", "Başlamış bekleyen tahmin"),
                ("feed_date_queries", "Sonuç akışının bu turdaki tarih sorgusu"),
                ("feed_date_candidates", "Sonuç akışındaki bekleyen tarih adayı"),
                ("feed_date_deferred", "Sonraki turda taranacak eski tarih"),
                ("feed_date_budget", "Spor başına tarih sorgu bütçesi"),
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
                ("team_history_query_candidates", "Takım geçmişi sorgu adayı"),
                ("team_history_queries", "Takım geçmişi sorgusu"),
                ("team_history_deferred_queries", "Sonraki uzlaştırma turuna bırakılan takım geçmişi sorgusu"),
                ("team_history_failed_queries", "Takım geçmişi sorgu hatası"),
                ("team_history_rows_seen", "Takım geçmişinde görülen maç kaydı"),
                ("team_history_parseable_finished_rows", "Takım geçmişinde tamamlanmış skor olarak ayrıştırılan kayıt"),
                ("team_history_identity_mismatch_rows", "Tamamlanmış olsa da tahmin kimliğiyle uyuşmayan takım geçmişi kaydı"),
                ("team_history_row_status_counts", "Takım geçmişi durum dağılımı"),
                ("team_history_verified_results", "Takım geçmişinden kesin kimlikle doğrulanan sonuç"),
                ("team_history_results_added", "Sonuç havuzuna eklenen takım geçmişi sonucu"),
            )
            for key, label in labels:
                value = stats.get(key)
                if value is not None:
                    lines.append(f"- {label}: {value}")
            for key, label in (
                ("team_history_error_samples", "Takım geçmişi sorgu hatası örneği"),
                ("team_history_row_samples", "Takım geçmişinden ham kayıt örneği"),
                ("team_history_identity_mismatch_samples", "Takım geçmişi kimlik uyuşmazlığı örneği"),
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
        retention = performance.get("grouped_metric_retention", {})
        if isinstance(retention, dict) and retention.get("total_groups") is not None:
            minimum = retention.get("minimum_observations_per_group", 5)
            lines.append(
                f"- Ayrıntılı lig/pazar arşivi: {retention.get('stored_groups', 0)}/"
                f"{retention.get('total_groups', 0)} grup saklandı; "
                f"{retention.get('suppressed_low_sample_groups', 0)} grup "
                f"{minimum} gözlem eşiğinin altında olduğu için ayrıntıdan çıkarıldı. "
                "Genel performans puanları tüm gözlemleri içerir."
            )
        winner_raw = performance.get("winner_performance", {})
        winner = winner_raw if isinstance(winner_raw, dict) else {}
        winner_count = int(winner.get("count", 0) or 0)
        winner_accuracy = winner.get("accuracy")
        winner_accuracy_text = (
            f"{winner_accuracy:.1%}"
            if isinstance(winner_accuracy, (int, float))
            else "HESAPLANAMADI"
        )
        mean_top_probability = winner.get("mean_top_probability")
        mean_top_probability_text = (
            f"{mean_top_probability:.1%}"
            if isinstance(mean_top_probability, (int, float))
            else "HESAPLANAMADI"
        )
        lines.extend([
            "",
            "### Maç sonucu tahmini güvenilirliği (maç başına tek kayıt)",
            f"- Tam ve doğrulanmış kazanan dağılımı olan maç: {winner_count}",
            f"- Kazanan yönü doğruluğu: {winner_accuracy_text}",
        ])
        interval = winner.get("accuracy_ci_95")
        if isinstance(interval, (list, tuple)) and len(interval) == 2:
            lines.append(
                f"- Kazanan yönü doğruluğu %95 Wilson aralığı: {float(interval[0]):.1%}–{float(interval[1]):.1%}"
            )
        lines.extend([
            f"- Ortalama en yüksek model olasılığı: {mean_top_probability_text}",
            f"- Çok sınıflı Brier (sınıf başına ortalama): {winner.get('brier')}",
            f"- Kazanan sonucu log-loss: {winner.get('log_loss')}",
            "- Not: Bu ölçüm maç başına tek sonuç yönünü sayar; pazar doğruluğu veya bahis getirisi değildir.",
        ])
        by_sport = winner.get("by_sport", {})
        if isinstance(by_sport, dict):
            for sport, values in by_sport.items():
                if not isinstance(values, dict):
                    continue
                accuracy = values.get("accuracy")
                accuracy_text = f"{accuracy:.1%}" if isinstance(accuracy, (int, float)) else "HESAPLANAMADI"
                interval = values.get("accuracy_ci_95")
                interval_text = (
                    f"{float(interval[0]):.1%}–{float(interval[1]):.1%}"
                    if isinstance(interval, (list, tuple)) and len(interval) == 2
                    else "HESAPLANAMADI"
                )
                lines.append(
                    f"- {sport.title()}: n={values.get('count', 0)} | "
                    f"doğruluk={accuracy_text} | %95 aralık={interval_text}"
                )
        threshold_blocks = winner.get("confidence_threshold_performance", {})
        if isinstance(threshold_blocks, dict):
            for threshold_key, threshold_data in sorted(threshold_blocks.items()):
                if not isinstance(threshold_data, dict):
                    continue
                try:
                    threshold_percent = round(float(threshold_key) * 100)
                except (TypeError, ValueError, OverflowError):
                    continue
                overall_threshold = threshold_data.get("overall", {})
                if not isinstance(overall_threshold, dict):
                    continue
                threshold_accuracy = overall_threshold.get("accuracy")
                threshold_accuracy_text = (
                    f"{threshold_accuracy:.1%}"
                    if isinstance(threshold_accuracy, (int, float))
                    else "HESAPLANAMADI"
                )
                threshold_ci = overall_threshold.get("accuracy_ci_95")
                threshold_ci_text = (
                    f"{float(threshold_ci[0]):.1%}–{float(threshold_ci[1]):.1%}"
                    if isinstance(threshold_ci, (list, tuple)) and len(threshold_ci) == 2
                    else "HESAPLANAMADI"
                )
                lines.append(
                    f"- Model güveni >= {threshold_percent}%: "
                    f"n={overall_threshold.get('count', 0)} | "
                    f"isabet={threshold_accuracy_text} | %95 Wilson={threshold_ci_text}"
                )
                threshold_sports = threshold_data.get("by_sport", {})
                if isinstance(threshold_sports, dict):
                    for sport, values in threshold_sports.items():
                        if not isinstance(values, dict):
                            continue
                        sport_accuracy = values.get("accuracy")
                        sport_accuracy_text = (
                            f"{sport_accuracy:.1%}"
                            if isinstance(sport_accuracy, (int, float))
                            else "HESAPLANAMADI"
                        )
                        lines.append(
                            f"  - {sport.title()} >= {threshold_percent}%: "
                            f"n={values.get('count', 0)} | isabet={sport_accuracy_text}"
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
        league_evidence = performance.get("league_market_evidence", {})
        if isinstance(league_evidence, dict):
            segments = league_evidence.get("segments", [])
            lines.extend([
                "",
                "### Lig ve bahis pazarı kanıtı (gerçekleşmiş sonuçlar)",
                f"- Ölçülen lig/pazar grubu: {league_evidence.get('segment_count', 0)}",
                f"- Kronolojik holdout'ta temel oranı geçen grup: {league_evidence.get('holdout_edge_segments', 0)}",
                f"- Pozitif ROI için %95 bootstrap alt sınırı sıfırın üzerinde olan grup: {league_evidence.get('positive_roi_evidence_segments', 0)}",
                f"- Tahmin holdout şartı: {league_evidence.get('minimum_train_fixtures', 30)} eğitim + {league_evidence.get('minimum_holdout_fixtures', 30)} sonraki maç.",
                f"- Gerçek bahis ROI şartı: en az {league_evidence.get('minimum_qualified_bets_for_roi_evidence', 30)} sonuçlanmış, tüm kapılardan geçmiş bahis.",
            ])
            if isinstance(segments, list):
                for sport in ("basketball", "football"):
                    selected_segments = [
                        row for row in segments
                        if isinstance(row, dict)
                        and row.get("sport") == sport
                        and (
                            int(row.get("unique_settled_fixtures", 0) or 0) >= 5
                            or int(row.get("qualified_bets_settled", 0) or 0) > 0
                        )
                    ]
                    selected_segments.sort(
                        key=lambda row: (
                            -int(row.get("unique_settled_fixtures", 0) or 0),
                            -int(row.get("qualified_bets_settled", 0) or 0),
                            str(row.get("competition", "")),
                            str(row.get("market", "")),
                        )
                    )
                    if selected_segments:
                        lines.append(f"- {sport.title()} lig/pazar ayrıntısı:")
                    for row in selected_segments[:10]:
                        holdout = row.get("holdout", {})
                        holdout_status = (
                            holdout.get("status", "UNKNOWN")
                            if isinstance(holdout, dict) else "UNKNOWN"
                        )
                        roi_ci = row.get("qualified_bet_roi_ci_95")
                        roi_ci_text = (
                            f"{float(roi_ci[0]):.1%}–{float(roi_ci[1]):.1%}"
                            if isinstance(roi_ci, (list, tuple)) and len(roi_ci) == 2
                            else "HESAPLANAMADI"
                        )
                        brier = row.get("brier")
                        log_loss = row.get("log_loss")
                        roi_value = row.get("qualified_bet_roi")
                        brier_text = f"{brier:.4f}" if isinstance(brier, (int, float)) else "—"
                        log_loss_text = f"{log_loss:.4f}" if isinstance(log_loss, (int, float)) else "—"
                        roi_text = f"{roi_value:.1%}" if isinstance(roi_value, (int, float)) else "—"
                        lines.append(
                            f"  - {row.get('competition')} | {row.get('market')} | "
                            f"model={row.get('model_version', 'UNKNOWN')} | "
                            f"maç n={row.get('unique_settled_fixtures', 0)} | "
                            f"Brier={brier_text} | log-loss={log_loss_text} | "
                            f"holdout={holdout_status} | "
                            f"sonuçlanmış nitelikli bahis={row.get('qualified_bets_settled', 0)} | "
                            f"ROI={roi_text} | ROI %95 aralığı={roi_ci_text} | "
                            f"bahis kanıtı={row.get('qualified_bet_evidence_status', 'UNKNOWN')}"
                        )
            lines.append(
                "- Model sürümleri birbirinden ayrı ölçülür; 'HOLDOUT_BEATS_TRAIN_BASELINE' tahmin kalitesi sinyalidir, gerçek bahis kârlılığı değildir. "
                "'POSITIVE_ROI_CONFIDENCE_INTERVAL' yalnızca doğrulanmış bahis sonuçları için raporlanır. ROI brüt 1 birim sabit bahis varsayımıdır; komisyon hariçtir."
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
