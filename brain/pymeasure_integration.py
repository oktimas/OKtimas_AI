"""pymeasure/pymeasure integration for OKTIMAS.

pymeasure/pymeasure (MIT) [1308] — optional Python package bridge with OKTIMAS memory.
https://github.com/pymeasure/pymeasure

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYMEASURE_AVAILABLE = False
_PYMEASURE_IMPORT_ERROR = None
try:
    import pymeasure  # type: ignore
    _PYMEASURE_AVAILABLE = True
    _PYMEASURE_IMPORT_ERROR = None
except BaseException as exc:
    _PYMEASURE_AVAILABLE = False
    _PYMEASURE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pymeasure")
_ENV_REQUIRED = ()


def is_pymeasure_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYMEASURE_AVAILABLE


def pymeasure_memory_add(text: str, namespace: str = "pymeasure") -> str:
    """Store a note in the OKTIMAS memory layer under the pymeasure/pymeasure namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pymeasure_memory_search(query: str, namespace: str = "pymeasure", k: int = 3) -> list:
    """Search OKTIMAS memory for pymeasure/pymeasure notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pymeasure_get_info() -> dict:
    """Return pymeasure/pymeasure integration info for discovery/registry."""
    info = {
        "name": "pymeasure/pymeasure",
        "repo": "https://github.com/pymeasure/pymeasure",
        "license": "MIT",
        "package": "PyMeasure",
        "available": _PYMEASURE_AVAILABLE,
        "load_error": _PYMEASURE_IMPORT_ERROR,
        "capabilities": [
            "is_pymeasure_available",
            "pymeasure_memory_add",
            "pymeasure_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pymeasure_available",
    "pymeasure_memory_add",
    "pymeasure_memory_search",
    "pymeasure_get_info",
]

if _PYMEASURE_AVAILABLE:
    _logger.info("pymeasure/pymeasure integration loaded")
else:
    _logger.debug("pymeasure/pymeasure not available - no-op bridge")
