"""AReaL integration for OKTIMAS.

AReaL (Apache-2.0) [75] — optional Python package bridge with OKTIMAS memory.
https://github.com/areal-project/AReaL

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AREAL_AVAILABLE = False
_AREAL_IMPORT_ERROR = None
try:
    import areal  # type: ignore
    _AREAL_AVAILABLE = True
    _AREAL_IMPORT_ERROR = None
except BaseException as exc:
    _AREAL_AVAILABLE = False
    _AREAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.areal")
_ENV_REQUIRED = ('AREAL_URL',)


def is_areal_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AREAL_AVAILABLE


def areal_memory_add(text: str, namespace: str = "areal") -> str:
    """Store a note in the OKTIMAS memory layer under the AReaL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def areal_memory_search(query: str, namespace: str = "areal", k: int = 3) -> list:
    """Search OKTIMAS memory for AReaL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def areal_get_info() -> dict:
    """Return AReaL integration info for discovery/registry."""
    info = {
        "name": "AReaL",
        "repo": "https://github.com/areal-project/AReaL",
        "license": "Apache-2.0",
        "package": "areal",
        "available": _AREAL_AVAILABLE,
        "load_error": _AREAL_IMPORT_ERROR,
        "capabilities": [
            "is_areal_available",
            "areal_memory_add",
            "areal_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_areal_available",
    "areal_memory_add",
    "areal_memory_search",
    "areal_get_info",
]

if _AREAL_AVAILABLE:
    _logger.info("AReaL integration loaded")
else:
    _logger.debug("AReaL not available - no-op bridge")
