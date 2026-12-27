"""Swarms integration for OKTIMAS.

Swarms (Apache-2.0) [B15] — optional Python package bridge with OKTIMAS memory.
https://github.com/kyegomez/swarms

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SWARMS_AVAILABLE = False
_SWARMS_IMPORT_ERROR = None
try:
    import swarms  # type: ignore
    _SWARMS_AVAILABLE = True
    _SWARMS_IMPORT_ERROR = None
except Exception as exc:
    _SWARMS_AVAILABLE = False
    _SWARMS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.swarms")
_ENV_REQUIRED = ()


def is_swarms_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SWARMS_AVAILABLE


def swarms_memory_add(text: str, namespace: str = "swarms") -> str:
    """Store a note in the OKTIMAS memory layer under the Swarms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def swarms_memory_search(query: str, namespace: str = "swarms", k: int = 3) -> list:
    """Search OKTIMAS memory for Swarms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def swarms_get_info() -> dict:
    """Return Swarms integration info for discovery/registry."""
    info = {
        "name": "Swarms",
        "repo": "https://github.com/kyegomez/swarms",
        "license": "Apache-2.0",
        "package": "swarms",
        "available": _SWARMS_AVAILABLE,
        "load_error": _SWARMS_IMPORT_ERROR,
        "capabilities": [
            "is_swarms_available",
            "swarms_memory_add",
            "swarms_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_swarms_available",
    "swarms_memory_add",
    "swarms_memory_search",
    "swarms_get_info",
]

if _SWARMS_AVAILABLE:
    _logger.info("Swarms integration loaded")
else:
    _logger.debug("Swarms not available - no-op bridge")
