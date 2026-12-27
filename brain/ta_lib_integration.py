"""TA-Lib integration for OKTIMAS.

TA-Lib (unverified) [585] — optional Python package bridge with OKTIMAS memory.
https://github.com/TA-Lib/ta-lib

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TA_LIB_AVAILABLE = False
_TA_LIB_IMPORT_ERROR = None
try:
    import talib  # type: ignore
    _TA_LIB_AVAILABLE = True
    _TA_LIB_IMPORT_ERROR = None
except BaseException as exc:
    _TA_LIB_AVAILABLE = False
    _TA_LIB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ta_lib")
_ENV_REQUIRED = ()


def is_ta_lib_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TA_LIB_AVAILABLE


def ta_lib_memory_add(text: str, namespace: str = "ta_lib") -> str:
    """Store a note in the OKTIMAS memory layer under the TA-Lib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ta_lib_memory_search(query: str, namespace: str = "ta_lib", k: int = 3) -> list:
    """Search OKTIMAS memory for TA-Lib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ta_lib_get_info() -> dict:
    """Return TA-Lib integration info for discovery/registry."""
    info = {
        "name": "TA-Lib",
        "repo": "https://github.com/TA-Lib/ta-lib",
        "license": "unverified",
        "package": "TA-Lib",
        "available": _TA_LIB_AVAILABLE,
        "load_error": _TA_LIB_IMPORT_ERROR,
        "capabilities": [
            "is_ta_lib_available",
            "ta_lib_memory_add",
            "ta_lib_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ta_lib_available",
    "ta_lib_memory_add",
    "ta_lib_memory_search",
    "ta_lib_get_info",
]

if _TA_LIB_AVAILABLE:
    _logger.info("TA-Lib integration loaded")
else:
    _logger.debug("TA-Lib not available - no-op bridge")
