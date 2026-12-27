"""Shared bounded JSON validation for optional official ML adapters."""
from __future__ import annotations

import json
import math
from typing import Any

MAX_JSON_CHARS = 65_536
MAX_ROWS = 2_000
MAX_FEATURES = 64


def is_finite_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except OverflowError:
        return False


def parse_matrix(
    raw: str,
    field: str,
    *,
    min_rows: int = 1,
) -> list[list[float]]:
    if not isinstance(raw, str) or not raw or len(raw) > MAX_JSON_CHARS:
        raise ValueError(f"{field} must be JSON text of at most {MAX_JSON_CHARS} characters")
    try:
        values = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{field} must contain valid JSON") from exc
    if (
        not isinstance(values, list)
        or not min_rows <= len(values) <= MAX_ROWS
        or not all(isinstance(row, list) for row in values)
    ):
        raise ValueError(f"{field} must contain {min_rows} to {MAX_ROWS} feature rows")
    width = len(values[0]) if values else 0
    if not 1 <= width <= MAX_FEATURES or any(len(row) != width for row in values):
        raise ValueError(f"{field} must have 1 to {MAX_FEATURES} consistent features")
    matrix = []
    for row_index, row in enumerate(values):
        normalized = []
        for column_index, value in enumerate(row):
            if not is_finite_number(value):
                raise ValueError(
                    f"{field}[{row_index}][{column_index}] must be a finite number"
                )
            normalized.append(float(value))
        matrix.append(normalized)
    return matrix


def parse_targets(raw: str, expected_rows: int, *, classification: bool) -> list[Any]:
    if not isinstance(raw, str) or not raw or len(raw) > MAX_JSON_CHARS:
        raise ValueError(f"y_json must be JSON text of at most {MAX_JSON_CHARS} characters")
    try:
        values = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("y_json must contain valid JSON") from exc
    if not isinstance(values, list) or len(values) != expected_rows:
        raise ValueError("y_json must contain one target per training row")
    if classification:
        if any(isinstance(value, bool) or not isinstance(value, (str, int, float)) for value in values):
            raise ValueError("classifier targets must be strings or finite numbers")
        if any(
            isinstance(value, (int, float)) and not is_finite_number(value)
            for value in values
        ):
            raise ValueError("classifier numeric targets must be finite")
        return values
    if any(not is_finite_number(value) for value in values):
        raise ValueError("regression targets must be finite numbers")
    return [float(value) for value in values]


def plain(value: Any) -> Any:
    if hasattr(value, "item"):
        return value.item()
    return value


__all__ = [
    "MAX_FEATURES",
    "MAX_JSON_CHARS",
    "MAX_ROWS",
    "is_finite_number",
    "parse_matrix",
    "parse_targets",
    "plain",
]
