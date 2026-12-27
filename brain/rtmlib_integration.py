"""rtmlib integration for OKTIMAS.

rtmlib (Apache License 2.0) [152] — optional Python package bridge with OKTIMAS memory.
https://github.com/Tau-J/rtmlib

License: Apache License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RTMLIB_AVAILABLE = False
_RTMLIB_IMPORT_ERROR = None
try:
    import rtmlib  # type: ignore
    _RTMLIB_AVAILABLE = True
    _RTMLIB_IMPORT_ERROR = None
except BaseException as exc:
    _RTMLIB_AVAILABLE = False
    _RTMLIB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rtmlib")
_ENV_REQUIRED = ('RTMLIB_URL',)


def is_rtmlib_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RTMLIB_AVAILABLE


def rtmlib_memory_add(text: str, namespace: str = "rtmlib") -> str:
    """Store a note in the OKTIMAS memory layer under the rtmlib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rtmlib_memory_search(query: str, namespace: str = "rtmlib", k: int = 3) -> list:
    """Search OKTIMAS memory for rtmlib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rtmlib_get_info() -> dict:
    """Return rtmlib integration info for discovery/registry."""
    info = {
        "name": "rtmlib",
        "repo": "https://github.com/Tau-J/rtmlib",
        "license": "Apache License 2.0",
        "package": "rtmlib",
        "available": _RTMLIB_AVAILABLE,
        "load_error": _RTMLIB_IMPORT_ERROR,
        "capabilities": [
            "is_rtmlib_available",
            "rtmlib_memory_add",
            "rtmlib_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rtmlib_available",
    "rtmlib_memory_add",
    "rtmlib_memory_search",
    "rtmlib_get_info",
]

if _RTMLIB_AVAILABLE:
    _logger.info("rtmlib integration loaded")
else:
    _logger.debug("rtmlib not available - no-op bridge")
