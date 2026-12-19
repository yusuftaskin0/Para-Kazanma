"""Fail-closed validation helpers for external and model data."""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Mapping

from .errors import DataValidationError, IdentityError

IDENTITY_KEYS = ("id", "match_id", "matchId", "fixture_id", "fixtureId", "pk")


def provider_match_id(record: Mapping[str, Any]) -> str:
    """Return only a provider-issued identifier; never synthesize one."""
    for key in IDENTITY_KEYS:
        value = record.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()

    # Log field names only: never expose provider payload values or secrets.
    available = ", ".join(sorted(str(key) for key in record.keys())[:40]) or "(kayıt boş)"
    raise IdentityError(
        "Sağlayıcı tarafından verilmiş gerçek maç kimliği bulunamadı. "
        f"Gelen kayıt alanları: {available}"
    )


def finite_number(value: Any, field_name: str) -> float:
    if isinstance(value, bool):
        raise DataValidationError(f"{field_name} sayısal olmalıdır.")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DataValidationError(f"{field_name} sayısal olmalıdır.") from exc
    if not math.isfinite(number):
        raise DataValidationError(f"{field_name} sonlu bir sayı olmalıdır.")
    return number


def parse_aware_datetime(value: Any, field_name: str = "datetime") -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise DataValidationError(f"{field_name} ISO-8601 biçiminde olmalıdır.") from exc
    else:
        raise DataValidationError(f"{field_name} tarih/saat biçiminde olmalıdır.")

    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise DataValidationError(f"{field_name} saat dilimi içermelidir.")
    return parsed.astimezone(timezone.utc)


def validate_probability_distribution(
    values: Mapping[str, Any], required: tuple[str, ...]
) -> dict[str, float]:
    if not required:
        raise DataValidationError("Olasılık dağılımı için pazar tanımı gerekli.")
    normalized = {key: finite_number(values.get(key), key) for key in required}
    if any(value < 0.0 or value > 1.0 for value in normalized.values()):
        raise DataValidationError("Olasılıklar 0-1 aralığında olmalıdır.")
    total = sum(normalized.values())
    if not math.isclose(total, 1.0, rel_tol=0.0, abs_tol=1e-6):
        raise DataValidationError(
            f"Olasılıkların toplamı 1 olmalıdır; bulunan: {total:.8f}."
        )
    return normalized
