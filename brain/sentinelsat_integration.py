"""sentinelsat integration for OKTIMAS.

sentinelsat (GPLv3+) [854] — optional Python package bridge with OKTIMAS memory.
https://github.com/sentinelsat/sentinelsat

License: GPLv3+. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SENTINELSAT_AVAILABLE = False
_SENTINELSAT_IMPORT_ERROR = None
try:
    import sentinelsat  # type: ignore
    _SENTINELSAT_AVAILABLE = True
    _SENTINELSAT_IMPORT_ERROR = None
except BaseException as exc:
    _SENTINELSAT_AVAILABLE = False
    _SENTINELSAT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sentinelsat")
_ENV_REQUIRED = ()


def is_sentinelsat_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SENTINELSAT_AVAILABLE


def sentinelsat_memory_add(text: str, namespace: str = "sentinelsat") -> str:
    """Store a note in the OKTIMAS memory layer under the sentinelsat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sentinelsat_memory_search(query: str, namespace: str = "sentinelsat", k: int = 3) -> list:
    """Search OKTIMAS memory for sentinelsat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sentinelsat_get_info() -> dict:
    """Return sentinelsat integration info for discovery/registry."""
    info = {
        "name": "sentinelsat",
        "repo": "https://github.com/sentinelsat/sentinelsat",
        "license": "GPLv3+",
        "package": "sentinelsat",
        "available": _SENTINELSAT_AVAILABLE,
        "load_error": _SENTINELSAT_IMPORT_ERROR,
        "capabilities": [
            "is_sentinelsat_available",
            "sentinelsat_memory_add",
            "sentinelsat_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sentinelsat_available",
    "sentinelsat_memory_add",
    "sentinelsat_memory_search",
    "sentinelsat_get_info",
]

if _SENTINELSAT_AVAILABLE:
    _logger.info("sentinelsat integration loaded")
else:
    _logger.debug("sentinelsat not available - no-op bridge")
