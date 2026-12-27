"""Petals integration for OKTIMAS.

Petals (MIT License) [397] — optional Python package bridge with OKTIMAS memory.
https://github.com/bigscience-workshop/petals

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PETALS_AVAILABLE = False
_PETALS_IMPORT_ERROR = None
try:
    import petals  # type: ignore
    _PETALS_AVAILABLE = True
    _PETALS_IMPORT_ERROR = None
except BaseException as exc:
    _PETALS_AVAILABLE = False
    _PETALS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.petals")
_ENV_REQUIRED = ('PETALS_URL',)


def is_petals_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PETALS_AVAILABLE


def petals_memory_add(text: str, namespace: str = "petals") -> str:
    """Store a note in the OKTIMAS memory layer under the Petals namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def petals_memory_search(query: str, namespace: str = "petals", k: int = 3) -> list:
    """Search OKTIMAS memory for Petals notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def petals_get_info() -> dict:
    """Return Petals integration info for discovery/registry."""
    info = {
        "name": "Petals",
        "repo": "https://github.com/bigscience-workshop/petals",
        "license": "MIT License",
        "package": "petals",
        "available": _PETALS_AVAILABLE,
        "load_error": _PETALS_IMPORT_ERROR,
        "capabilities": [
            "is_petals_available",
            "petals_memory_add",
            "petals_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_petals_available",
    "petals_memory_add",
    "petals_memory_search",
    "petals_get_info",
]

if _PETALS_AVAILABLE:
    _logger.info("Petals integration loaded")
else:
    _logger.debug("Petals not available - no-op bridge")
