"""Lightweight data validation helpers prior to full migration validation."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .schema_loader import ColumnSchema, TableSchema


class ValidationError(Exception):
    """Raised when generated data fails basic validation."""


def sanitize_rows(table_schema: TableSchema, rows: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Apply lightweight checks and coerce values before persistence."""

    cleaned_rows: List[Dict[str, Any]] = []
    errors: List[str] = []

    for idx, row in enumerate(rows, start=1):
        sanitized_row: Dict[str, Any] = {}
        for column in table_schema.columns:
            value = row.get(column.name)
            cleaned_value, error = _coerce_value(column, value)
            if error:
                errors.append(f"Row {idx} column '{column.name}': {error}")
            sanitized_row[column.name] = cleaned_value
        cleaned_rows.append(sanitized_row)

    for column in table_schema.columns:
        if column.is_marker:
            continue
        if not column.is_required:
            continue
        missing = [idx for idx, row in enumerate(cleaned_rows, start=1) if _is_blank(row[column.name])]
        if missing:
            errors.append(f"Required column '{column.name}' missing values in rows {missing}")

    return cleaned_rows, errors


def _coerce_value(column: ColumnSchema, value: Any) -> Tuple[Any, str]:
    if column.is_marker:
        return "", ""

    if _is_blank(value):
        return "", ""

    normalized_type = column.normalized_type

    try:
        if normalized_type == "NUMBER":
            return _coerce_number(value), ""
        if normalized_type == "BOOLEAN":
            return _coerce_boolean(value), ""
        if normalized_type == "ARRAY":
            return _coerce_array(value), ""
        # LOOKUP, ENUM, DATE and TEXT remain string-based
        return str(value), ""
    except ValueError as exc:
        return value, str(exc)


def _coerce_number(value: Any) -> Any:
    if isinstance(value, (int, float)):
        return value
    return float(str(value).replace(",", "").strip())


def _coerce_boolean(value: Any) -> str:
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    text = str(value).strip().lower()
    if text in {"true", "yes", "1"}:
        return "TRUE"
    if text in {"false", "no", "0"}:
        return "FALSE"
    raise ValueError("Expected boolean-like value")


def _coerce_array(value: Any) -> str:
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    return str(value)


def _is_blank(value: Any) -> bool:
    return value in (None, "", [])
