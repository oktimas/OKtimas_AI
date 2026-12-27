"""TPOT integration for OKTIMAS.

TPOT (LGPL-3.0) [B347] — optional Python package bridge with OKTIMAS memory.
https://github.com/EpistasisLab/tpot

License: LGPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TPOT_AVAILABLE = False
_TPOT_IMPORT_ERROR = None
try:
    import tpot  # type: ignore
    _TPOT_AVAILABLE = True
    _TPOT_IMPORT_ERROR = None
except Exception as exc:
    _TPOT_AVAILABLE = False
    _TPOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tpot")
_ENV_REQUIRED = ()


def is_tpot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TPOT_AVAILABLE


def tpot_memory_add(text: str, namespace: str = "tpot") -> str:
    """Store a note in the OKTIMAS memory layer under the TPOT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tpot_memory_search(query: str, namespace: str = "tpot", k: int = 3) -> list:
    """Search OKTIMAS memory for TPOT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tpot_get_info() -> dict:
    """Return TPOT integration info for discovery/registry."""
    info = {
        "name": "TPOT",
        "repo": "https://github.com/EpistasisLab/tpot",
        "license": "LGPL-3.0",
        "package": "tpot",
        "available": _TPOT_AVAILABLE,
        "load_error": _TPOT_IMPORT_ERROR,
        "capabilities": [
            "is_tpot_available",
            "tpot_memory_add",
            "tpot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tpot_available",
    "tpot_memory_add",
    "tpot_memory_search",
    "tpot_get_info",
]

if _TPOT_AVAILABLE:
    _logger.info("TPOT integration loaded")
else:
    _logger.debug("TPOT not available - no-op bridge")
