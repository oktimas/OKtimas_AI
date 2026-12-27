"""MLForecast integration for OKTIMAS.

MLForecast (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nixtla/mlforecast

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLFORECAST_URL',)
_MLFORECAST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLFORECAST_ENDPOINT = _val
        break
_MLFORECAST_AVAILABLE = bool(_MLFORECAST_ENDPOINT)
_MLFORECAST_IMPORT_ERROR = None if _MLFORECAST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MLForecast adapter"
)


_logger = logging.getLogger("oktimas.mlforecast")


def is_mlforecast_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLFORECAST_AVAILABLE


def mlforecast_memory_add(text: str, namespace: str = "mlforecast") -> str:
    """Store a note in the OKTIMAS memory layer under the MLForecast namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlforecast_memory_search(query: str, namespace: str = "mlforecast", k: int = 3) -> list:
    """Search OKTIMAS memory for MLForecast notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlforecast_get_info() -> dict:
    """Return MLForecast integration info for discovery/registry."""
    return {
        "name": "MLForecast",
        "repo": "https://github.com/nixtla/mlforecast",
        "license": "unverified",
        "kind": "adapter",
        "available": _MLFORECAST_AVAILABLE,
        "load_error": _MLFORECAST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlforecast_available",
            "mlforecast_memory_add",
            "mlforecast_memory_search",
        ],
    }


__all__ = [
    "is_mlforecast_available",
    "mlforecast_memory_add",
    "mlforecast_memory_search",
    "mlforecast_get_info",
]

if _MLFORECAST_AVAILABLE:
    _logger.info("MLForecast adapter configured")
else:
    _logger.debug("MLForecast adapter not configured")
