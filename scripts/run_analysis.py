from __future__ import annotations

"""
QUANTITATIVE RISK ENGINE V7.3
Advanced Statistical Models

Desteklenen sporlar:
- Football
- Basketball

Çalıştırılan yöntemler:
- Markov Chain
- Bayesian Predictive Model
- Poisson Regression (futbol)
- Latin Hypercube Sampling
- Scenario Analysis

Veri şartı nedeniyle kontrollü olarak bekletilenler:
- Bayesian Network
- Hidden Markov Model
- Neural Network
- Particle Swarm Optimization
- Genetic Algorithm

ÖNEMLİ:
Bu modül ana tahmin motorunun yerine geçmez.
Her model ayrı sonuç üretir.
NOT_RUN durumundaki modeller tahmin üretmiş sayılmaz.
"""

import math
from typing import Any

import numpy as np


# ============================================================
# CONFIGURATION
# ============================================================

ADVANCED_RUNS = 20_000
LHS_RUNS = 20_000

MIN_MARKOV_MATCHES = 6
MIN_POISSON_MATCHES = 12
MIN_BAYES_MATCHES = 5

DEFAULT_SEED = 731


# ============================================================
# GENERAL HELPERS
# ============================================================

def _valid_values(values: list[Any]) -> np.ndarray:
    result = []

    for value in values:
        try:
            number = float(value)

            if math.isfinite(number):
                result.append(number)

        except (TypeError, ValueError, OverflowError):
            continue

    return np.asarray(result, dtype=float)


def _history_values(
    history: list[dict],
    key: str,
) -> list[float]:

    values = []

    for item in history:
        value = item.get(key)

        try:
            number = float(value)

            if math.isfinite(number) and number >= 0:
                values.append(number)

        except (TypeError, ValueError, OverflowError):
            continue

    return values


def _ordered_history(history: list[dict]) -> list[dict]:
    """
    Geçmiş maçları eskiden yeniye sıralar.
    Tarihi olmayan kayıtlar Markov zaman sıralamasında kullanılmaz.
    """

    valid = [
        item for item in history
        if item.get("date") is not None
    ]

    return sorted(
        valid,
        key=lambda item: item["date"],
    )


def _result_probabilities(
    home: np.ndarray,
    away: np.ndarray,
) -> dict:

    if home.size == 0 or away.size == 0:
        raise ValueError("Simülasyon dizileri boş.")

    return {
        "home_win": float(np.mean(home > away)),
        "draw": float(np.mean(home == away)),
        "away_win": float(np.mean(home < away)),
        "home_mean": float(np.mean(home)),
        "away_mean": float(np.mean(away)),
        "total_mean": float(np.mean(home + away)),
    }


def _not_run(reason: str, matches: int | None = None) -> dict:
    result = {
        "status": "NOT_RUN",
        "reason": reason,
    }

    if matches is not None:
        result["matches"] = matches

    return result


# ============================================================
# 1. MARKOV CHAIN
# ============================================================

def _team_markov_chain(history: list[dict]) -> dict:
    """
    Takımın geçmiş W/D/L durumları arasındaki geçişleri hesaplar.

    Bu sonuç doğrudan maçın 1-X-2 olasılığı değildir.
    Yalnızca takımın kendi geçmiş form geçişlerini gösterir.
    """

    ordered = _ordered_history(history)

    if len(ordered) < MIN_MARKOV_MATCHES:
        return _not_run(
            f"Markov Chain için en az {MIN_MARKOV_MATCHES} "
            "tarihli maç gerekli.",
            len(ordered),
        )

    states = []

    for item in ordered:
        try:
            scored = float(item["scored"])
            conceded = float(item["conceded"])
        except (KeyError, TypeError, ValueError):
            continue

        if scored > conceded:
            states.append("W")
        elif scored < conceded:
            states.append("L")
        else:
            states.append("D")

    if len(states) < MIN_MARKOV_MATCHES:
        return _not_run(
            "Geçerli sonuç dizisi oluşturulamadı.",
            len(states),
        )

    labels = ["W", "D", "L"]
    indexes = {
        label: index
        for index, label in enumerate(labels)
    }

    # Laplace smoothing: sıfır olasılık sorununu azaltır.
    matrix = np.ones((3, 3), dtype=float)

    for previous, current in zip(states[:-1], states[1:]):
        matrix[
            indexes[previous],
            indexes[current],
        ] += 1.0

    matrix /= matrix.sum(axis=1, keepdims=True)

    current_state = states[-1]
    next_probabilities = matrix[indexes[current_state]]

    return {
        "status": "RUN",
        "matches": len(states),
        "last_state": current_state,
        "next_state_probabilities": {
            label: float(next_probabilities[indexes[label]])
            for label in labels
        },
        "transition_matrix": matrix.tolist(),
        "note": (
            "Takımın geçmiş sonuç geçiş modelidir. "
            "Tek başına maç sonucu tahmini olarak kullanılmaz."
        ),
    }


def run_markov_chain(
    home_history: list[dict],
    away_history: list[dict],
) -> dict:

    return {
        "status": "RUN",
        "home": _team_markov_chain(home_history),
        "away": _team_markov_chain(away_history),
    }


# ============================================================
# 2. BAYESIAN PREDICTIVE MODEL
# ============================================================

def run_bayesian_predictive(
    sport: str,
    home_history: list[dict],
    away_history: list[dict],
    home_expected: float,
    away_expected: float,
    home_sd: float,
    away_sd: float,
    rng: np.random.Generator,
) -> dict:
    """
    Futbol:
        Gamma-Poisson posterior predictive model.

    Basketbol:
        Normal posterior predictive model.

    Bu model mevcut geçmiş skorlarına dayanır.
    """

    home_scores = _valid_values(
        _history_values(home_history, "scored")
    )

    away_scores = _valid_values(
        _history_values(away_history, "scored")
    )

    if (
        len(home_scores) < MIN_BAYES_MATCHES
        or len(away_scores) < MIN_BAYES_MATCHES
    ):
        return _not_run(
            "Bayesçi tahmin için her iki takımda da "
            f"en az {MIN_BAYES_MATCHES} geçerli skor gerekli."
        )

    if sport == "football":
        # Gamma-Poisson eşlenik önsel-posterior yaklaşımı.
        prior_alpha = 0.5
        prior_beta = 0.5

        home_rate = rng.gamma(
            shape=prior_alpha + home_scores.sum(),
            scale=1.0 / (prior_beta + len(home_scores)),
            size=ADVANCED_RUNS,
        )

        away_rate = rng.gamma(
            shape=prior_alpha + away_scores.sum(),
            scale=1.0 / (prior_beta + len(away_scores)),
            size=ADVANCED_RUNS,
        )

        home_sim = rng.poisson(home_rate)
        away_sim = rng.poisson(away_rate)

        method = "Gamma-Poisson Posterior Predictive"

    elif sport == "basketball":
        # Zayıf önsel ile ortalama skorun posterior dağılımı.
        prior_strength = 3.0

        home_variance = max(
            25.0,
            float(np.var(home_scores, ddof=1)),
        )

        away_variance = max(
            25.0,
            float(np.var(away_scores, ddof=1)),
        )

        home_posterior_mean = (
            prior_strength * home_expected
            + home_scores.sum()
        ) / (prior_strength + len(home_scores))

        away_posterior_mean = (
            prior_strength * away_expected
            + away_scores.sum()
        ) / (prior_strength + len(away_scores))

        home_posterior_variance = (
            home_variance / (prior_strength + len(home_scores))
        )

        away_posterior_variance = (
            away_variance / (prior_strength + len(away_scores))
        )

        home_mean_draws = rng.normal(
            home_posterior_mean,
            math.sqrt(home_posterior_variance),
            ADVANCED_RUNS,
        )

        away_mean_draws = rng.normal(
            away_posterior_mean,
            math.sqrt(away_posterior_variance),
            ADVANCED_RUNS,
        )

        home_sim = np.maximum(
            0,
            np.rint(
                rng.normal(
                    home_mean_draws,
                    max(5.0, home_sd),
                )
            ),
        )

        away_sim = np.maximum(
            0,
            np.rint(
                rng.normal(
                    away_mean_draws,
                    max(5.0, away_sd),
                )
            ),
        )

        method = "Normal Posterior Predictive"

    else:
        return _not_run(
            f"Desteklenmeyen spor: {sport}"
        )

    return {
        "status": "RUN",
        "method": method,
        "runs": ADVANCED_RUNS,
        **_result_probabilities(home_sim, away_sim),
        "note": (
            "Geçmiş takım skorlarına dayalı Bayesçi "
            "posterior tahminidir. Bağımsız veri doğrulaması değildir."
        ),
    }


# ============================================================
# 3. POISSON REGRESSION
# ============================================================

def run_poisson_regression(
    history: list[dict],
) -> dict:
    """
    Zamana bağlı keşifsel Poisson regresyonu.

    Bağımsız değişken:
        Geçmiş maçların sıralı zaman indeksi.

    Bu basit model rakip gücü veya lig ortalaması düzeltmesi yapmaz.
    """

    ordered = _ordered_history(history)

    scores = _valid_values(
        _history_values(ordered, "scored")
    )

    if len(scores) < MIN_POISSON_MATCHES:
        return _not_run(
            "Poisson Regression için en az "
            f"{MIN_POISSON_MATCHES} geçerli maç gerekli.",
            len(scores),
        )

    n = len(scores)

    x = np.linspace(-1.0, 1.0, n)

    design = np.column_stack([
        np.ones(n),
        x,
    ])

    beta = np.array([
        math.log(max(0.05, float(np.mean(scores)))),
        0.0,
    ])

    penalty = np.diag([1e-8, 1.0])

    try:
        for _ in range(80):
            eta = np.clip(
                design @ beta,
                -5.0,
                8.0,
            )

            mu = np.exp(eta)
            weights = np.maximum(mu, 1e-6)

            z = eta + (scores - mu) / weights

            lhs = (
                design.T
                @ (weights[:, None] * design)
                + penalty
            )

            rhs = design.T @ (weights * z)

            updated = np.linalg.solve(lhs, rhs)

            if np.max(np.abs(updated - beta)) < 1e-7:
                beta = updated
                break

            beta = updated

        next_x = 1.0 + (2.0 / max(1, n - 1))

        prediction = float(
            np.exp(
                np.clip(
                    beta[0] + beta[1] * next_x,
                    -5.0,
                    8.0,
                )
            )
        )

        return {
            "status": "RUN",
            "matches": n,
            "next_score_trend_estimate": prediction,
            "intercept": float(beta[0]),
            "time_coefficient": float(beta[1]),
            "note": (
                "Keşifsel zamansal Poisson regresyonudur. "
                "Rakip gücü, lig ortalaması ve kadro etkisi içermez. "
                "Ana tahminin yerine geçmez."
            ),
        }

    except (
        np.linalg.LinAlgError,
        FloatingPointError,
        ValueError,
    ) as exc:

        return _not_run(
            f"Poisson regresyon hesaplama hatası: "
            f"{type(exc).__name__}",
            n,
        )


# ============================================================
# 4. LATIN HYPERCUBE SAMPLING
# ============================================================

def run_latin_hypercube(
    sport: str,
    home_expected: float,
    away_expected: float,
    home_sd: float,
    away_sd: float,
    rng: np.random.Generator,
) -> dict:
    """
    İki parametreli Latin Hypercube örneklemesi.

    Takımların beklenen skorları ±%15 aralığında örneklenir.
    Bu aralık bir varsayımdır; gerçek sakatlık veya kadro bilgisi değildir.
    """

    n = LHS_RUNS

    home_uniform = (
        np.arange(n) + rng.random(n)
    ) / n

    away_uniform = (
        np.arange(n) + rng.random(n)
    ) / n

    rng.shuffle(home_uniform)
    rng.shuffle(away_uniform)

    home_factor = 0.85 + 0.30 * home_uniform
    away_factor = 0.85 + 0.30 * away_uniform

    if sport == "football":
        home_sim = rng.poisson(
            np.maximum(
                0.05,
                home_expected * home_factor,
            )
        )

        away_sim = rng.poisson(
            np.maximum(
                0.05,
                away_expected * away_factor,
            )
        )

    elif sport == "basketball":
        home_sim = np.maximum(
            0,
            np.rint(
                rng.normal(
                    home_expected * home_factor,
                    max(5.0, home_sd),
                )
            ),
        )

        away_sim = np.maximum(
            0,
            np.rint(
                rng.normal(
                    away_expected * away_factor,
                    max(5.0, away_sd),
                )
            ),
        )

    else:
        return _not_run(
            f"Desteklenmeyen spor: {sport}"
        )

    return {
        "status": "RUN",
        "runs": n,
        "parameter_range": "Beklenen skorlar için ±%15",
        **_result_probabilities(home_sim, away_sim),
        "note": (
            "Latin Hypercube parametre örneklemesidir. "
            "Model doğruluğunun kanıtı değildir."
        ),
    }


# ============================================================
# 5. SCENARIO ANALYSIS
# ============================================================

def run_scenario_analysis(
    sport: str,
    home_expected: float,
    away_expected: float,
    home_sd: float,
    away_sd: float,
    rng: np.random.Generator,
) -> dict:

    scenario_definitions = {
        "base": (1.00, 1.00),
        "home_weaker": (0.90, 1.00),
        "away_weaker": (1.00, 0.90),
        "both_weaker": (0.90, 0.90),
        "both_stronger": (1.10, 1.10),
    }

    scenarios = {}

    for name, factors in scenario_definitions.items():
        home_factor, away_factor = factors

        if sport == "football":
            home_sim = rng.poisson(
                max(0.05, home_expected * home_factor),
                ADVANCED_RUNS,
            )

            away_sim = rng.poisson(
                max(0.05, away_expected * away_factor),
                ADVANCED_RUNS,
            )

        elif sport == "basketball":
            home_sim = np.maximum(
                0,
                np.rint(
                    rng.normal(
                        home_expected * home_factor,
                        max(5.0, home_sd),
                        ADVANCED_RUNS,
                    )
                ),
            )

            away_sim = np.maximum(
                0,
                np.rint(
                    rng.normal(
                        away_expected * away_factor,
                        max(5.0, away_sd),
                        ADVANCED_RUNS,
                    )
                ),
            )

        else:
            return _not_run(
                f"Desteklenmeyen spor: {sport}"
            )

        scenarios[name] = _result_probabilities(
            home_sim,
            away_sim,
        )

    return {
        "status": "RUN",
        "runs_per_scenario": ADVANCED_RUNS,
        "scenarios": scenarios,
        "note": (
            "Varsayımsal skor senaryolarıdır. "
            "Gerçek kadro veya sakatlık bilgisi değildir."
        ),
    }


# ============================================================
# 6. METHODS REQUIRING MORE DATA
# ============================================================

def unavailable_models() -> dict:
    """
    Bu modeller isim olarak sisteme eklenmiştir.
    Ancak mevcut veri yapısı bunları güvenilir biçimde eğitmek
    ve test etmek için yeterli değildir.
    """

    return {
        "bayesian_network": _not_run(
            "Bayesian Network için yeterli ortak değişken tablosu, "
            "etiketli maç örneklemi ve doğrulama verisi bulunmuyor."
        ),

        "hidden_markov_model": _not_run(
            "Hidden Markov Model için maç içi zaman serisi veya "
            "durum gözlemleri bulunmuyor."
        ),

        "neural_network": _not_run(
            "Neural Network için lig genelinde yeterli etiketli "
            "eğitim ve bağımsız test veri seti bulunmuyor."
        ),

        "particle_swarm": _not_run(
            "Particle Swarm Optimization için doğrulanmış amaç "
            "fonksiyonu ve bağımsız doğrulama veri seti bulunmuyor."
        ),

        "genetic_algorithm": _not_run(
            "Genetic Algorithm için doğrulanmış amaç fonksiyonu "
            "ve bağımsız doğrulama veri seti bulunmuyor."
        ),
    }


# ============================================================
# MAIN ADVANCED MODEL RUNNER
# ============================================================

def run_advanced_models(
    sport: str,
    home_history: list[dict],
    away_history: list[dict],
    home_expected: float,
    away_expected: float,
    home_sd: float = 8.0,
    away_sd: float = 8.0,
    seed: int = DEFAULT_SEED,
) -> dict:
    """
    Gelişmiş modellerin tamamını tek noktadan çalıştırır.

    RUN:
        Model hesaplandı.

    NOT_RUN:
        Gerekli veri veya koşul mevcut değil.

    Hata:
        Model bazında mümkün olduğunca kontrollü yakalanır.
    """

    if sport not in ("football", "basketball"):
        raise ValueError(
            f"Desteklenmeyen spor: {sport}"
        )

    rng = np.random.default_rng(seed)

    result = {
        "engine": "Advanced Models V7.3",
        "sport": sport,
        "markov_chain": None,
        "bayesian_predictive": None,
        "poisson_regression": None,
        "latin_hypercube": None,
        "scenario_analysis": None,
        "bayesian_network": None,
        "hidden_markov_model": None,
        "neural_network": None,
        "particle_swarm": None,
        "genetic_algorithm": None,
    }

    # Markov Chain
    try:
        result["markov_chain"] = run_markov_chain(
            home_history,
            away_history,
        )
    except Exception as exc:
        result["markov_chain"] = _not_run(
            f"Markov hesaplama hatası: {type(exc).__name__}"
        )

    # Bayesian Predictive
    try:
        result["bayesian_predictive"] = run_bayesian_predictive(
            sport=sport,
            home_history=home_history,
            away_history=away_history,
            home_expected=home_expected,
            away_expected=away_expected,
            home_sd=home_sd,
            away_sd=away_sd,
            rng=rng,
        )
    except Exception as exc:
        result["bayesian_predictive"] = _not_run(
            f"Bayesian hesaplama hatası: {type(exc).__name__}"
        )

    # Poisson Regression
    if sport == "football":
        result["poisson_regression"] = {
            "home": run_poisson_regression(home_history),
            "away": run_poisson_regression(away_history),
        }
    else:
        result["poisson_regression"] = _not_run(
            "Bu sürümde basketbol için Poisson regresyonu "
            "ana skor modeli olarak kullanılmıyor."
        )

    # Latin Hypercube
    try:
        result["latin_hypercube"] = run_latin_hypercube(
            sport=sport,
            home_expected=home_expected,
            away_expected=away_expected,
            home_sd=home_sd,
            away_sd=away_sd,
            rng=rng,
        )
    except Exception as exc:
        result["latin_hypercube"] = _not_run(
            f"Latin Hypercube hatası: {type(exc).__name__}"
        )

    # Scenario Analysis
    try:
        result["scenario_analysis"] = run_scenario_analysis(
            sport=sport,
            home_expected=home_expected,
            away_expected=away_expected,
            home_sd=home_sd,
            away_sd=away_sd,
            rng=rng,
        )
    except Exception as exc:
        result["scenario_analysis"] = _not_run(
            f"Scenario Analysis hatası: {type(exc).__name__}"
        )

    # Data-gated methods
    result.update(unavailable_models())

    # Summary
    run_count = 0
    not_run_count = 0

    def inspect(value: Any) -> None:
        nonlocal run_count, not_run_count

        if isinstance(value, dict):
            status = value.get("status")

            if status == "RUN":
                run_count += 1

            elif status == "NOT_RUN":
                not_run_count += 1

            for child in value.values():
                if isinstance(child, dict):
                    inspect(child)

    for key, value in result.items():
        if key != "engine" and key != "sport":
            inspect(value)

    result["summary"] = {
        "run_status_records": run_count,
        "not_run_status_records": not_run_count,
        "note": (
            "Bu sayılar model durum kayıtlarıdır; "
            "bağımsız doğrulama veya başarı oranı değildir."
        ),
    }

    return result
