"""DEAP integration for OKTIMAS.

DEAP (LGPL) [356] — optional Python package bridge with OKTIMAS memory.
https://github.com/DEAP/deap

License: LGPL. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEAP_AVAILABLE = False
_DEAP_IMPORT_ERROR = None
try:
    import deap  # type: ignore
    _DEAP_AVAILABLE = True
    _DEAP_IMPORT_ERROR = None
except BaseException as exc:
    _DEAP_AVAILABLE = False
    _DEAP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.deap")
_ENV_REQUIRED = ()


def is_deap_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEAP_AVAILABLE


def deap_memory_add(text: str, namespace: str = "deap") -> str:
    """Store a note in the OKTIMAS memory layer under the DEAP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deap_memory_search(query: str, namespace: str = "deap", k: int = 3) -> list:
    """Search OKTIMAS memory for DEAP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deap_get_info() -> dict:
    """Return DEAP integration info for discovery/registry."""
    info = {
        "name": "DEAP",
        "repo": "https://github.com/DEAP/deap",
        "license": "LGPL",
        "package": "deap",
        "available": _DEAP_AVAILABLE,
        "load_error": _DEAP_IMPORT_ERROR,
        "capabilities": [
            "is_deap_available",
            "deap_memory_add",
            "deap_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_deap_available",
    "deap_memory_add",
    "deap_memory_search",
    "deap_get_info",
]

if _DEAP_AVAILABLE:
    _logger.info("DEAP integration loaded")
else:
    _logger.debug("DEAP not available - no-op bridge")
