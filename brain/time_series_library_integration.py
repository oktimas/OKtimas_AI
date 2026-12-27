"""Time-Series-Library integration for OKTIMAS.

Time-Series-Library (unverified) [371] — optional Python package bridge with OKTIMAS memory.
https://github.com/thuml/Time-Series-Library

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TIME_SERIES_LIBRARY_AVAILABLE = False
_TIME_SERIES_LIBRARY_IMPORT_ERROR = None
try:
    import tslib  # type: ignore
    _TIME_SERIES_LIBRARY_AVAILABLE = True
    _TIME_SERIES_LIBRARY_IMPORT_ERROR = None
except BaseException as exc:
    _TIME_SERIES_LIBRARY_AVAILABLE = False
    _TIME_SERIES_LIBRARY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.time_series_library")
_ENV_REQUIRED = ()


def is_time_series_library_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TIME_SERIES_LIBRARY_AVAILABLE


def time_series_library_memory_add(text: str, namespace: str = "time_series_library") -> str:
    """Store a note in the OKTIMAS memory layer under the Time-Series-Library namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def time_series_library_memory_search(query: str, namespace: str = "time_series_library", k: int = 3) -> list:
    """Search OKTIMAS memory for Time-Series-Library notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def time_series_library_get_info() -> dict:
    """Return Time-Series-Library integration info for discovery/registry."""
    info = {
        "name": "Time-Series-Library",
        "repo": "https://github.com/thuml/Time-Series-Library",
        "license": "unverified",
        "package": "tslib",
        "available": _TIME_SERIES_LIBRARY_AVAILABLE,
        "load_error": _TIME_SERIES_LIBRARY_IMPORT_ERROR,
        "capabilities": [
            "is_time_series_library_available",
            "time_series_library_memory_add",
            "time_series_library_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_time_series_library_available",
    "time_series_library_memory_add",
    "time_series_library_memory_search",
    "time_series_library_get_info",
]

if _TIME_SERIES_LIBRARY_AVAILABLE:
    _logger.info("Time-Series-Library integration loaded")
else:
    _logger.debug("Time-Series-Library not available - no-op bridge")
