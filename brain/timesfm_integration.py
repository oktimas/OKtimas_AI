"""TimesFM integration for OKTIMAS.

Google time-series foundation model inference.
https://github.com/google-research/timesfm

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TIMESFM_AVAILABLE = False
_TIMESFM_IMPORT_ERROR = None
try:
    import timesfm  # type: ignore
    _TIMESFM_AVAILABLE = True
    _TIMESFM_IMPORT_ERROR = None
except Exception as exc:
    _TIMESFM_AVAILABLE = False
    _TIMESFM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.timesfm")
_ENV_REQUIRED = ()


def is_timesfm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TIMESFM_AVAILABLE


def timesfm_memory_add(text: str, namespace: str = "timesfm") -> str:
    """Store a note in the OKTIMAS memory layer under the TimesFM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def timesfm_memory_search(query: str, namespace: str = "timesfm", k: int = 3) -> list:
    """Search OKTIMAS memory for TimesFM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def timesfm_get_info() -> dict:
    """Return TimesFM integration info for discovery/registry."""
    info = {
        "name": "TimesFM",
        "repo": "https://github.com/google-research/timesfm",
        "license": "Apache-2.0",
        "package": "timesfm",
        "available": _TIMESFM_AVAILABLE,
        "load_error": _TIMESFM_IMPORT_ERROR,
        "capabilities": [
            "is_timesfm_available",
            "timesfm_memory_add",
            "timesfm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_timesfm_available",
    "timesfm_memory_add",
    "timesfm_memory_search",
    "timesfm_get_info",
]

if _TIMESFM_AVAILABLE:
    _logger.info("TimesFM integration loaded")
else:
    _logger.debug("TimesFM not available - no-op bridge")
