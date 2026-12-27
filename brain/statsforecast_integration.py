"""StatsForecast integration for OKtimas — Statistical forecasting support.

Provides OKtimas-native access to StatsForecast's statistical forecasting models.
"""
from __future__ import annotations

import math
import warnings
from typing import Any

_STATSFORECAST_AVAILABLE = False
_STATSFORECAST_IMPORT_ERROR = None
try:
    from statsforecast import StatsForecast
    _STATSFORECAST_AVAILABLE = True
except (ImportError, OSError) as exc:
    _STATSFORECAST_AVAILABLE = False
    _STATSFORECAST_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"
    warnings.warn(
        f"StatsForecast integration unavailable ({_STATSFORECAST_IMPORT_ERROR}); "
        'install with: pip install ".[statsforecast]"'
    )

from brain import memory_layer as ml


_MAX_OBSERVATIONS = 5000
_MAX_HORIZON = 365
_FREQUENCIES = {"D", "H", "W", "MS", "M", "Q", "Y"}
_MODEL_NAMES = {"autoarima", "autoets", "autotheta", "naive", "seasonalnaive"}
_SEASON_LENGTHS = {"D": 7, "H": 24, "W": 52, "MS": 12, "M": 12, "Q": 4, "Y": 1}


def is_statsforecast_available() -> bool:
    """Check if statsforecast is available."""
    return _STATSFORECAST_AVAILABLE


def get_statsforecast_status() -> str:
    """Get status of statsforecast integration."""
    if _STATSFORECAST_AVAILABLE:
        return "🟡 StatsForecast available"
    return "⚪ StatsForecast not installed"


def statsforecast_memory_add(text: str, namespace: str = "statsforecast") -> str:
    """Add memory using StatsForecast format."""
    full_text = f"[statsforecast] {text}"
    return ml.mem_add(full_text, ns=namespace)


def statsforecast_memory_search(query: str, namespace: str = "statsforecast", k: int = 3) -> list:
    """Search memory using StatsForecast query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def statsforecast_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[statsforecast] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def _forecast_components():
    if not _STATSFORECAST_AVAILABLE:
        raise RuntimeError(
            "StatsForecast is unavailable; install the optional `statsforecast` extra"
        )
    import pandas as pd
    from statsforecast.models import AutoARIMA, AutoETS, AutoTheta, Naive, SeasonalNaive

    return StatsForecast, pd.DataFrame, {
        "autoarima": AutoARIMA,
        "autoets": AutoETS,
        "autotheta": AutoTheta,
        "naive": Naive,
        "seasonalnaive": SeasonalNaive,
    }


def _json_value(value: Any) -> Any:
    if hasattr(value, "item"):
        value = value.item()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def statsforecast_tool(
    op: str = "info",
    series: list[dict[str, Any]] | None = None,
    model: str = "autoarima",
    horizon: int = 7,
    freq: str = "D",
) -> dict[str, Any]:
    """Run a bounded local StatsForecast model on caller-provided observations."""
    if op == "info":
        return {
            "name": "StatsForecast",
            "repo": "https://github.com/Nixtla/statsforecast",
            "license": "Apache-2.0",
            "available": _STATSFORECAST_AVAILABLE,
            "import_error": _STATSFORECAST_IMPORT_ERROR,
            "network": "not used",
            "capabilities": ["forecast"],
        }
    if op != "forecast":
        raise ValueError("op must be one of: info, forecast")
    if isinstance(horizon, bool) or not isinstance(horizon, int) or not 1 <= horizon <= _MAX_HORIZON:
        raise ValueError(f"horizon must be an integer from 1 to {_MAX_HORIZON}")
    if not isinstance(freq, str) or freq.upper() not in _FREQUENCIES:
        raise ValueError("freq must be one of: D, H, W, MS, M, Q, Y")
    if not isinstance(model, str) or model.lower() not in _MODEL_NAMES:
        raise ValueError(f"model must be one of: {', '.join(sorted(_MODEL_NAMES))}")
    if not isinstance(series, list) or not 3 <= len(series) <= _MAX_OBSERVATIONS:
        raise ValueError(f"series must contain 3 to {_MAX_OBSERVATIONS} observation rows")

    normalized_rows = []
    counts_by_id: dict[str, int] = {}
    for index, row in enumerate(series):
        if not isinstance(row, dict) or not {"unique_id", "ds", "y"} <= row.keys():
            raise ValueError(f"series row {index} must include unique_id, ds, and y")
        if not isinstance(row["unique_id"], str) or not row["unique_id"].strip():
            raise ValueError(f"series row {index} has an invalid unique_id")
        value = row["y"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"series row {index} has a non-finite numeric y value")
        if not isinstance(row["ds"], str) or not row["ds"].strip():
            raise ValueError(f"series row {index} has an invalid ds value")
        series_id = row["unique_id"].strip()
        counts_by_id[series_id] = counts_by_id.get(series_id, 0) + 1
        normalized_rows.append(
            {"unique_id": series_id, "ds": row["ds"].strip(), "y": float(value)}
        )
    if any(count < 3 for count in counts_by_id.values()):
        raise ValueError("each unique_id must have at least three observations")

    model_key = model.lower()
    if model_key == "seasonalnaive":
        season_length = _SEASON_LENGTHS[freq.upper()]
        if any(count < season_length for count in counts_by_id.values()):
            raise ValueError(
                f"seasonalnaive with {freq.upper()} frequency requires at least "
                f"{season_length} observations per unique_id"
            )
        model_options = {"season_length": season_length}
    else:
        model_options = {}
    forecast_class, dataframe, model_factories = _forecast_components()
    forecaster_model = model_factories[model_key](**model_options)
    runner = forecast_class(models=[forecaster_model], freq=freq.upper(), n_jobs=1)
    frame = runner.forecast(df=dataframe(normalized_rows), h=horizon)
    records = frame.to_dict(orient="records")
    output = []
    for record in records:
        output.append({key: _json_value(value) for key, value in record.items()})
    return {"model": model_key, "frequency": freq.upper(), "horizon": horizon, "forecast": output}