"""Prophet integration for OKTIMAS.

Provides select Prophet capabilities integrated into the OKTIMAS framework.
Prophet is a procedure for forecasting time-series data based on an additive model.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import math
from typing import Any

# Prophet (and the matplotlib it drags in) is imported on FIRST USE, never at boot:
# the pair costs ~5s of the agent's startup.  `_PROPHET_AVAILABLE` stays None until
# something asks, so the probe runs at most once.
_PROPHET_AVAILABLE: bool | None = None
_PROPHET_IMPORT_ERROR = None
_Prophet = None


def _probe_prophet() -> bool:
    """Import Prophet (and pandas) once, on demand."""
    global _PROPHET_AVAILABLE, _PROPHET_IMPORT_ERROR, _Prophet
    if _PROPHET_AVAILABLE is None:
        try:
            from prophet import Prophet as _P
            import pandas as _pd  # noqa: F401
            _Prophet = _P
            _PROPHET_AVAILABLE = True
        except (ImportError, OSError) as exc:
            _PROPHET_AVAILABLE = False
            _PROPHET_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"
    return bool(_PROPHET_AVAILABLE)


_MAX_OBSERVATIONS = 5000
_MAX_HORIZON = 365
_FREQUENCIES = {"D", "H", "W", "MS", "M", "Q", "Y"}


def is_prophet_available() -> bool:
    """Check if Prophet is available in the current environment (probes once)."""
    return _probe_prophet()


def create_prophet_forecaster(**kwargs):
    """Create a Prophet forecaster integrated with OKTIMAS."""
    if not _probe_prophet():
        raise RuntimeError("Prophet is unavailable; install the optional `prophet` extra")
    model = _Prophet(**kwargs)
    return {
        "model": model,
        "mode": "prophet_forecasting",
        "config": kwargs,
        "status": "integration_loaded",
    }


def _forecast_components():
    if not _probe_prophet():
        raise RuntimeError("Prophet is unavailable; install the optional `prophet` extra")
    import pandas as pd

    return _Prophet, pd.DataFrame


def _json_value(value: Any) -> Any:
    if hasattr(value, "item"):
        value = value.item()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def prophet_tool(
    op: str = "info",
    series: list[dict[str, Any]] | None = None,
    horizon: int = 7,
    freq: str = "D",
) -> dict[str, Any]:
    """Run a bounded local Prophet forecast on caller-provided observations."""
    if op == "info":
        return {
            "name": "Prophet",
            "repo": "https://github.com/facebook/prophet",
            "license": "MIT",
            "available": _probe_prophet(),
            "import_error": _PROPHET_IMPORT_ERROR,
            "network": "not used",
            "capabilities": ["forecast"],
        }
    if op != "forecast":
        raise ValueError("op must be one of: info, forecast")
    if isinstance(horizon, bool) or not isinstance(horizon, int) or not 1 <= horizon <= _MAX_HORIZON:
        raise ValueError(f"horizon must be an integer from 1 to {_MAX_HORIZON}")
    if not isinstance(freq, str) or freq.upper() not in _FREQUENCIES:
        raise ValueError("freq must be one of: D, H, W, MS, M, Q, Y")
    if not isinstance(series, list) or not 2 <= len(series) <= _MAX_OBSERVATIONS:
        raise ValueError(f"series must contain 2 to {_MAX_OBSERVATIONS} observation rows")

    rows = []
    for index, row in enumerate(series):
        if not isinstance(row, dict) or not {"ds", "y"} <= row.keys():
            raise ValueError(f"series row {index} must include ds and y")
        if not isinstance(row["ds"], str) or not row["ds"].strip():
            raise ValueError(f"series row {index} has an invalid ds value")
        value = row["y"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"series row {index} has a non-finite numeric y value")
        rows.append({"ds": row["ds"].strip(), "y": float(value)})

    prophet_class, dataframe = _forecast_components()
    model = prophet_class()
    model.fit(dataframe(rows))
    future = model.make_future_dataframe(
        periods=horizon, freq=freq.upper(), include_history=False
    )
    predictions = model.predict(future)
    columns = ["ds", "yhat", "yhat_lower", "yhat_upper"]
    records = predictions[columns].to_dict(orient="records")
    return {
        "model": "prophet",
        "frequency": freq.upper(),
        "horizon": horizon,
        "forecast": [
            {key: _json_value(value) for key, value in record.items()}
            for record in records
        ],
    }


def prophet_memory_add(text: str, namespace: str = "prophet") -> str:
    """Add memory using Prophet format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prophet_memory_search(query: str, namespace: str = "prophet", k: int = 3) -> list:
    """Search memory using Prophet query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_prophet_available",
    "create_prophet_forecaster",
    "prophet_tool",
    "prophet_get_info",
    "prophet_memory_add",
    "prophet_memory_search",
]

import logging as _log_mod
_logger = _log_mod.getLogger("oktimas.prophet")
# Never probe at import: boot must stay fast.
if _PROPHET_AVAILABLE is False:
    _logger.debug("Prophet not available - integration will be no-op")
elif _PROPHET_AVAILABLE is True:
    _logger.debug("Prophet integration ready (already probed)")
else:
    _logger.debug("Prophet deferred until first use")


def prophet_get_info() -> dict:
    """Return prophet integration info for discovery/registry."""
    return {
        "name": "Prophet",
        "url": "https://github.com/facebook/prophet",
        "available": is_prophet_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("prophet_") and callable(globals()[n])
        ),
    }
