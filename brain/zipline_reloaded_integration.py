"""Zipline Reloaded integration for OKTIMAS.

Event-driven backtesting engine (community fork).
https://github.com/stefan-jansen/zipline-reloaded

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ZIPLINE_RELOADED_AVAILABLE = False
_ZIPLINE_RELOADED_IMPORT_ERROR = None
try:
    import zipline  # type: ignore
    _ZIPLINE_RELOADED_AVAILABLE = True
    _ZIPLINE_RELOADED_IMPORT_ERROR = None
except Exception as exc:
    _ZIPLINE_RELOADED_AVAILABLE = False
    _ZIPLINE_RELOADED_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.zipline_reloaded")
_ENV_REQUIRED = ()


def is_zipline_reloaded_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ZIPLINE_RELOADED_AVAILABLE


def zipline_reloaded_memory_add(text: str, namespace: str = "zipline_reloaded") -> str:
    """Store a note in the OKTIMAS memory layer under the Zipline Reloaded namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zipline_reloaded_memory_search(query: str, namespace: str = "zipline_reloaded", k: int = 3) -> list:
    """Search OKTIMAS memory for Zipline Reloaded notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zipline_reloaded_get_info() -> dict:
    """Return Zipline Reloaded integration info for discovery/registry."""
    info = {
        "name": "Zipline Reloaded",
        "repo": "https://github.com/stefan-jansen/zipline-reloaded",
        "license": "Apache-2.0",
        "package": "zipline-reloaded",
        "available": _ZIPLINE_RELOADED_AVAILABLE,
        "load_error": _ZIPLINE_RELOADED_IMPORT_ERROR,
        "capabilities": [
            "is_zipline_reloaded_available",
            "zipline_reloaded_memory_add",
            "zipline_reloaded_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_zipline_reloaded_available",
    "zipline_reloaded_memory_add",
    "zipline_reloaded_memory_search",
    "zipline_reloaded_get_info",
]

if _ZIPLINE_RELOADED_AVAILABLE:
    _logger.info("Zipline Reloaded integration loaded")
else:
    _logger.debug("Zipline Reloaded not available - no-op bridge")
