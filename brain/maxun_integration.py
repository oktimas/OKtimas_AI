"""Maxun integration for OKTIMAS.

Maxun (MIT) [38] — optional Python package bridge with OKTIMAS memory.
https://github.com/getmaxun/maxun

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MAXUN_AVAILABLE = False
_MAXUN_IMPORT_ERROR = None
try:
    import maxun  # type: ignore
    _MAXUN_AVAILABLE = True
    _MAXUN_IMPORT_ERROR = None
except BaseException as exc:
    _MAXUN_AVAILABLE = False
    _MAXUN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.maxun")
_ENV_REQUIRED = ('MAXUN_URL',)


def is_maxun_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MAXUN_AVAILABLE


def maxun_memory_add(text: str, namespace: str = "maxun") -> str:
    """Store a note in the OKTIMAS memory layer under the Maxun namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maxun_memory_search(query: str, namespace: str = "maxun", k: int = 3) -> list:
    """Search OKTIMAS memory for Maxun notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maxun_get_info() -> dict:
    """Return Maxun integration info for discovery/registry."""
    info = {
        "name": "Maxun",
        "repo": "https://github.com/getmaxun/maxun",
        "license": "MIT",
        "package": "maxun",
        "available": _MAXUN_AVAILABLE,
        "load_error": _MAXUN_IMPORT_ERROR,
        "capabilities": [
            "is_maxun_available",
            "maxun_memory_add",
            "maxun_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_maxun_available",
    "maxun_memory_add",
    "maxun_memory_search",
    "maxun_get_info",
]

if _MAXUN_AVAILABLE:
    _logger.info("Maxun integration loaded")
else:
    _logger.debug("Maxun not available - no-op bridge")
