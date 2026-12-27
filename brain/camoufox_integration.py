"""Camoufox integration for OKTIMAS.

Camoufox (MIT) [B79] — optional Python package bridge with OKTIMAS memory.
https://github.com/daijro/camoufox

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CAMOUFOX_AVAILABLE = False
_CAMOUFOX_IMPORT_ERROR = None
try:
    import camoufox  # type: ignore
    _CAMOUFOX_AVAILABLE = True
    _CAMOUFOX_IMPORT_ERROR = None
except Exception as exc:
    _CAMOUFOX_AVAILABLE = False
    _CAMOUFOX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.camoufox")
_ENV_REQUIRED = ()


def is_camoufox_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CAMOUFOX_AVAILABLE


def camoufox_memory_add(text: str, namespace: str = "camoufox") -> str:
    """Store a note in the OKTIMAS memory layer under the Camoufox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camoufox_memory_search(query: str, namespace: str = "camoufox", k: int = 3) -> list:
    """Search OKTIMAS memory for Camoufox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def camoufox_get_info() -> dict:
    """Return Camoufox integration info for discovery/registry."""
    info = {
        "name": "Camoufox",
        "repo": "https://github.com/daijro/camoufox",
        "license": "MIT",
        "package": "camoufox",
        "available": _CAMOUFOX_AVAILABLE,
        "load_error": _CAMOUFOX_IMPORT_ERROR,
        "capabilities": [
            "is_camoufox_available",
            "camoufox_memory_add",
            "camoufox_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_camoufox_available",
    "camoufox_memory_add",
    "camoufox_memory_search",
    "camoufox_get_info",
]

if _CAMOUFOX_AVAILABLE:
    _logger.info("Camoufox integration loaded")
else:
    _logger.debug("Camoufox not available - no-op bridge")
