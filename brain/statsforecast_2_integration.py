"""StatsForecast integration for OKTIMAS.

StatsForecast (Apache Software License 2.0) [1164] — optional Python package bridge with OKTIMAS memory.
https://github.com/Nixtla/statsforecast

License: Apache Software License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STATSFORECAST_2_AVAILABLE = False
_STATSFORECAST_2_IMPORT_ERROR = None
try:
    import statsforecast  # type: ignore
    _STATSFORECAST_2_AVAILABLE = True
    _STATSFORECAST_2_IMPORT_ERROR = None
except BaseException as exc:
    _STATSFORECAST_2_AVAILABLE = False
    _STATSFORECAST_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.statsforecast_2")
_ENV_REQUIRED = ()


def is_statsforecast_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STATSFORECAST_2_AVAILABLE


def statsforecast_2_memory_add(text: str, namespace: str = "statsforecast_2") -> str:
    """Store a note in the OKTIMAS memory layer under the StatsForecast namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def statsforecast_2_memory_search(query: str, namespace: str = "statsforecast_2", k: int = 3) -> list:
    """Search OKTIMAS memory for StatsForecast notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def statsforecast_2_get_info() -> dict:
    """Return StatsForecast integration info for discovery/registry."""
    info = {
        "name": "StatsForecast",
        "repo": "https://github.com/Nixtla/statsforecast",
        "license": "Apache Software License 2.0",
        "package": "statsforecast",
        "available": _STATSFORECAST_2_AVAILABLE,
        "load_error": _STATSFORECAST_2_IMPORT_ERROR,
        "capabilities": [
            "is_statsforecast_2_available",
            "statsforecast_2_memory_add",
            "statsforecast_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_statsforecast_2_available",
    "statsforecast_2_memory_add",
    "statsforecast_2_memory_search",
    "statsforecast_2_get_info",
]

if _STATSFORECAST_2_AVAILABLE:
    _logger.info("StatsForecast integration loaded")
else:
    _logger.debug("StatsForecast not available - no-op bridge")
