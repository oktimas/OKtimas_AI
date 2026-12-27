"""Cua integration for OKTIMAS.

Cua (MIT) [10] — optional Python package bridge with OKTIMAS memory.
https://github.com/trycua/cua

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CUA_AVAILABLE = False
_CUA_IMPORT_ERROR = None
try:
    import cua  # type: ignore
    _CUA_AVAILABLE = True
    _CUA_IMPORT_ERROR = None
except BaseException as exc:
    _CUA_AVAILABLE = False
    _CUA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cua")
_ENV_REQUIRED = ('CUA_URL',)


def is_cua_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CUA_AVAILABLE


def cua_memory_add(text: str, namespace: str = "cua") -> str:
    """Store a note in the OKTIMAS memory layer under the Cua namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cua_memory_search(query: str, namespace: str = "cua", k: int = 3) -> list:
    """Search OKTIMAS memory for Cua notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cua_get_info() -> dict:
    """Return Cua integration info for discovery/registry."""
    info = {
        "name": "Cua",
        "repo": "https://github.com/trycua/cua",
        "license": "MIT",
        "package": "cua",
        "available": _CUA_AVAILABLE,
        "load_error": _CUA_IMPORT_ERROR,
        "capabilities": [
            "is_cua_available",
            "cua_memory_add",
            "cua_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cua_available",
    "cua_memory_add",
    "cua_memory_search",
    "cua_get_info",
]

if _CUA_AVAILABLE:
    _logger.info("Cua integration loaded")
else:
    _logger.debug("Cua not available - no-op bridge")
