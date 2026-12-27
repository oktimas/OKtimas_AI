"""Norfair integration for OKTIMAS.

Norfair (BSD-3-Clause) [142] — optional Python package bridge with OKTIMAS memory.
https://github.com/tryolabs/norfair

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NORFAIR_AVAILABLE = False
_NORFAIR_IMPORT_ERROR = None
try:
    import norfair  # type: ignore
    _NORFAIR_AVAILABLE = True
    _NORFAIR_IMPORT_ERROR = None
except BaseException as exc:
    _NORFAIR_AVAILABLE = False
    _NORFAIR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.norfair")
_ENV_REQUIRED = ('NORFAIR_URL',)


def is_norfair_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NORFAIR_AVAILABLE


def norfair_memory_add(text: str, namespace: str = "norfair") -> str:
    """Store a note in the OKTIMAS memory layer under the Norfair namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def norfair_memory_search(query: str, namespace: str = "norfair", k: int = 3) -> list:
    """Search OKTIMAS memory for Norfair notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def norfair_get_info() -> dict:
    """Return Norfair integration info for discovery/registry."""
    info = {
        "name": "Norfair",
        "repo": "https://github.com/tryolabs/norfair",
        "license": "BSD-3-Clause",
        "package": "norfair",
        "available": _NORFAIR_AVAILABLE,
        "load_error": _NORFAIR_IMPORT_ERROR,
        "capabilities": [
            "is_norfair_available",
            "norfair_memory_add",
            "norfair_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_norfair_available",
    "norfair_memory_add",
    "norfair_memory_search",
    "norfair_get_info",
]

if _NORFAIR_AVAILABLE:
    _logger.info("Norfair integration loaded")
else:
    _logger.debug("Norfair not available - no-op bridge")
