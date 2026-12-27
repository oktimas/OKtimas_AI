"""Modin integration for OKTIMAS.

Modin (Apache-2.0) [B323] — optional Python package bridge with OKTIMAS memory.
https://github.com/modin-project/modin

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MODIN_AVAILABLE = False
_MODIN_IMPORT_ERROR = None
try:
    import modin  # type: ignore
    _MODIN_AVAILABLE = True
    _MODIN_IMPORT_ERROR = None
except Exception as exc:
    _MODIN_AVAILABLE = False
    _MODIN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.modin")
_ENV_REQUIRED = ()


def is_modin_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MODIN_AVAILABLE


def modin_memory_add(text: str, namespace: str = "modin") -> str:
    """Store a note in the OKTIMAS memory layer under the Modin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def modin_memory_search(query: str, namespace: str = "modin", k: int = 3) -> list:
    """Search OKTIMAS memory for Modin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def modin_get_info() -> dict:
    """Return Modin integration info for discovery/registry."""
    info = {
        "name": "Modin",
        "repo": "https://github.com/modin-project/modin",
        "license": "Apache-2.0",
        "package": "modin",
        "available": _MODIN_AVAILABLE,
        "load_error": _MODIN_IMPORT_ERROR,
        "capabilities": [
            "is_modin_available",
            "modin_memory_add",
            "modin_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_modin_available",
    "modin_memory_add",
    "modin_memory_search",
    "modin_get_info",
]

if _MODIN_AVAILABLE:
    _logger.info("Modin integration loaded")
else:
    _logger.debug("Modin not available - no-op bridge")
