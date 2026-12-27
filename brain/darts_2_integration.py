"""Darts integration for OKTIMAS.

Darts (unverified) [1165] — optional Python package bridge with OKTIMAS memory.
https://github.com/unit8co/darts

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DARTS_2_AVAILABLE = False
_DARTS_2_IMPORT_ERROR = None
try:
    import darts  # type: ignore
    _DARTS_2_AVAILABLE = True
    _DARTS_2_IMPORT_ERROR = None
except BaseException as exc:
    _DARTS_2_AVAILABLE = False
    _DARTS_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.darts_2")
_ENV_REQUIRED = ()


def is_darts_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DARTS_2_AVAILABLE


def darts_2_memory_add(text: str, namespace: str = "darts_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Darts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def darts_2_memory_search(query: str, namespace: str = "darts_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Darts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def darts_2_get_info() -> dict:
    """Return Darts integration info for discovery/registry."""
    info = {
        "name": "Darts",
        "repo": "https://github.com/unit8co/darts",
        "license": "unverified",
        "package": "darts",
        "available": _DARTS_2_AVAILABLE,
        "load_error": _DARTS_2_IMPORT_ERROR,
        "capabilities": [
            "is_darts_2_available",
            "darts_2_memory_add",
            "darts_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_darts_2_available",
    "darts_2_memory_add",
    "darts_2_memory_search",
    "darts_2_get_info",
]

if _DARTS_2_AVAILABLE:
    _logger.info("Darts integration loaded")
else:
    _logger.debug("Darts not available - no-op bridge")
