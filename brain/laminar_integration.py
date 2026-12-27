"""Laminar integration for OKTIMAS.

Laminar (Apache-2.0) [B236] — optional Python package bridge with OKTIMAS memory.
https://github.com/lmnr-ai/lmnr

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LAMINAR_AVAILABLE = False
_LAMINAR_IMPORT_ERROR = None
try:
    import lmnr  # type: ignore
    _LAMINAR_AVAILABLE = True
    _LAMINAR_IMPORT_ERROR = None
except Exception as exc:
    _LAMINAR_AVAILABLE = False
    _LAMINAR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.laminar")
_ENV_REQUIRED = ('LMNR_PROJECT_API_KEY',)


def is_laminar_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LAMINAR_AVAILABLE


def laminar_memory_add(text: str, namespace: str = "laminar") -> str:
    """Store a note in the OKTIMAS memory layer under the Laminar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def laminar_memory_search(query: str, namespace: str = "laminar", k: int = 3) -> list:
    """Search OKTIMAS memory for Laminar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def laminar_get_info() -> dict:
    """Return Laminar integration info for discovery/registry."""
    info = {
        "name": "Laminar",
        "repo": "https://github.com/lmnr-ai/lmnr",
        "license": "Apache-2.0",
        "package": "lmnr",
        "available": _LAMINAR_AVAILABLE,
        "load_error": _LAMINAR_IMPORT_ERROR,
        "capabilities": [
            "is_laminar_available",
            "laminar_memory_add",
            "laminar_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_laminar_available",
    "laminar_memory_add",
    "laminar_memory_search",
    "laminar_get_info",
]

if _LAMINAR_AVAILABLE:
    _logger.info("Laminar integration loaded")
else:
    _logger.debug("Laminar not available - no-op bridge")
