"""rateslib integration for OKTIMAS.

rateslib (unverified) [609] — optional Python package bridge with OKTIMAS memory.
https://github.com/attack68/rateslib

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RATESLIB_AVAILABLE = False
_RATESLIB_IMPORT_ERROR = None
try:
    import rateslib  # type: ignore
    _RATESLIB_AVAILABLE = True
    _RATESLIB_IMPORT_ERROR = None
except BaseException as exc:
    _RATESLIB_AVAILABLE = False
    _RATESLIB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rateslib")
_ENV_REQUIRED = ()


def is_rateslib_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RATESLIB_AVAILABLE


def rateslib_memory_add(text: str, namespace: str = "rateslib") -> str:
    """Store a note in the OKTIMAS memory layer under the rateslib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rateslib_memory_search(query: str, namespace: str = "rateslib", k: int = 3) -> list:
    """Search OKTIMAS memory for rateslib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rateslib_get_info() -> dict:
    """Return rateslib integration info for discovery/registry."""
    info = {
        "name": "rateslib",
        "repo": "https://github.com/attack68/rateslib",
        "license": "unverified",
        "package": "rateslib",
        "available": _RATESLIB_AVAILABLE,
        "load_error": _RATESLIB_IMPORT_ERROR,
        "capabilities": [
            "is_rateslib_available",
            "rateslib_memory_add",
            "rateslib_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rateslib_available",
    "rateslib_memory_add",
    "rateslib_memory_search",
    "rateslib_get_info",
]

if _RATESLIB_AVAILABLE:
    _logger.info("rateslib integration loaded")
else:
    _logger.debug("rateslib not available - no-op bridge")
