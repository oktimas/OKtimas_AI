"""tsfresh integration for OKTIMAS.

tsfresh (MIT) [364] — optional Python package bridge with OKTIMAS memory.
https://github.com/blue-yonder/tsfresh

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TSFRESH_AVAILABLE = False
_TSFRESH_IMPORT_ERROR = None
try:
    import tsfresh  # type: ignore
    _TSFRESH_AVAILABLE = True
    _TSFRESH_IMPORT_ERROR = None
except BaseException as exc:
    _TSFRESH_AVAILABLE = False
    _TSFRESH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tsfresh")
_ENV_REQUIRED = ()


def is_tsfresh_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TSFRESH_AVAILABLE


def tsfresh_memory_add(text: str, namespace: str = "tsfresh") -> str:
    """Store a note in the OKTIMAS memory layer under the tsfresh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tsfresh_memory_search(query: str, namespace: str = "tsfresh", k: int = 3) -> list:
    """Search OKTIMAS memory for tsfresh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tsfresh_get_info() -> dict:
    """Return tsfresh integration info for discovery/registry."""
    info = {
        "name": "tsfresh",
        "repo": "https://github.com/blue-yonder/tsfresh",
        "license": "MIT",
        "package": "tsfresh",
        "available": _TSFRESH_AVAILABLE,
        "load_error": _TSFRESH_IMPORT_ERROR,
        "capabilities": [
            "is_tsfresh_available",
            "tsfresh_memory_add",
            "tsfresh_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tsfresh_available",
    "tsfresh_memory_add",
    "tsfresh_memory_search",
    "tsfresh_get_info",
]

if _TSFRESH_AVAILABLE:
    _logger.info("tsfresh integration loaded")
else:
    _logger.debug("tsfresh not available - no-op bridge")
