"""Shared request decoding helpers kept private to input adapters."""

from __future__ import annotations

from collections.abc import Mapping

from app.routes.contracts.errors import InvalidContractInput


def reject_unknown_fields(payload: Mapping[str, object], allowed: set[str]) -> None:
    unknown = sorted(set(payload) - allowed)
    if unknown:
        raise InvalidContractInput(f"Unknown field(s): {', '.join(unknown)}.")


def require_non_empty_string(payload: Mapping[str, object], field: str) -> str:
    value = payload.get(field)
    if not isinstance(value, str) or not value.strip():
        raise InvalidContractInput(f"'{field}' must be a non-empty string.")
    return value.strip()


def require_positive_integer(payload: Mapping[str, object], field: str) -> int:
    value = payload.get(field)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise InvalidContractInput(f"'{field}' must be a positive integer.")
    return value


def require_iso_date(payload: Mapping[str, object], field: str) -> str:
    from datetime import date

    value = require_non_empty_string(payload, field)
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as error:
        raise InvalidContractInput(f"'{field}' must use YYYY-MM-DD format.") from error
