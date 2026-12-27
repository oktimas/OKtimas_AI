"""Altair integration for OKTIMAS.

Altair (BSD-3-Clause) [B311] — optional Python package bridge with OKTIMAS memory.
https://github.com/vega/altair

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ALTAIR_AVAILABLE = False
_ALTAIR_IMPORT_ERROR = None
try:
    import altair  # type: ignore
    _ALTAIR_AVAILABLE = True
    _ALTAIR_IMPORT_ERROR = None
except Exception as exc:
    _ALTAIR_AVAILABLE = False
    _ALTAIR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.altair")
_ENV_REQUIRED = ()


def is_altair_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ALTAIR_AVAILABLE


def altair_memory_add(text: str, namespace: str = "altair") -> str:
    """Store a note in the OKTIMAS memory layer under the Altair namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def altair_memory_search(query: str, namespace: str = "altair", k: int = 3) -> list:
    """Search OKTIMAS memory for Altair notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def altair_get_info() -> dict:
    """Return Altair integration info for discovery/registry."""
    info = {
        "name": "Altair",
        "repo": "https://github.com/vega/altair",
        "license": "BSD-3-Clause",
        "package": "altair",
        "available": _ALTAIR_AVAILABLE,
        "load_error": _ALTAIR_IMPORT_ERROR,
        "capabilities": [
            "is_altair_available",
            "altair_memory_add",
            "altair_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_altair_available",
    "altair_memory_add",
    "altair_memory_search",
    "altair_get_info",
]

if _ALTAIR_AVAILABLE:
    _logger.info("Altair integration loaded")
else:
    _logger.debug("Altair not available - no-op bridge")
