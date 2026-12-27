"""ta integration for OKTIMAS.

ta (The MIT License (MIT)) [587] — optional Python package bridge with OKTIMAS memory.
https://github.com/bukosabino/ta

License: The MIT License (MIT). Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TA_AVAILABLE = False
_TA_IMPORT_ERROR = None
try:
    import ta  # type: ignore
    _TA_AVAILABLE = True
    _TA_IMPORT_ERROR = None
except BaseException as exc:
    _TA_AVAILABLE = False
    _TA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ta")
_ENV_REQUIRED = ()


def is_ta_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TA_AVAILABLE


def ta_memory_add(text: str, namespace: str = "ta") -> str:
    """Store a note in the OKTIMAS memory layer under the ta namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ta_memory_search(query: str, namespace: str = "ta", k: int = 3) -> list:
    """Search OKTIMAS memory for ta notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ta_get_info() -> dict:
    """Return ta integration info for discovery/registry."""
    info = {
        "name": "ta",
        "repo": "https://github.com/bukosabino/ta",
        "license": "The MIT License (MIT)",
        "package": "ta",
        "available": _TA_AVAILABLE,
        "load_error": _TA_IMPORT_ERROR,
        "capabilities": [
            "is_ta_available",
            "ta_memory_add",
            "ta_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ta_available",
    "ta_memory_add",
    "ta_memory_search",
    "ta_get_info",
]

if _TA_AVAILABLE:
    _logger.info("ta integration loaded")
else:
    _logger.debug("ta not available - no-op bridge")
