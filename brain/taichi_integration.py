"""Taichi integration for OKTIMAS.

Taichi (Apache Software License) [360] — optional Python package bridge with OKTIMAS memory.
https://github.com/taichi-dev/taichi

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TAICHI_AVAILABLE = False
_TAICHI_IMPORT_ERROR = None
try:
    import taichi  # type: ignore
    _TAICHI_AVAILABLE = True
    _TAICHI_IMPORT_ERROR = None
except BaseException as exc:
    _TAICHI_AVAILABLE = False
    _TAICHI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.taichi")
_ENV_REQUIRED = ('TAICHI_URL',)


def is_taichi_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TAICHI_AVAILABLE


def taichi_memory_add(text: str, namespace: str = "taichi") -> str:
    """Store a note in the OKTIMAS memory layer under the Taichi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def taichi_memory_search(query: str, namespace: str = "taichi", k: int = 3) -> list:
    """Search OKTIMAS memory for Taichi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def taichi_get_info() -> dict:
    """Return Taichi integration info for discovery/registry."""
    info = {
        "name": "Taichi",
        "repo": "https://github.com/taichi-dev/taichi",
        "license": "Apache Software License",
        "package": "taichi",
        "available": _TAICHI_AVAILABLE,
        "load_error": _TAICHI_IMPORT_ERROR,
        "capabilities": [
            "is_taichi_available",
            "taichi_memory_add",
            "taichi_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_taichi_available",
    "taichi_memory_add",
    "taichi_memory_search",
    "taichi_get_info",
]

if _TAICHI_AVAILABLE:
    _logger.info("Taichi integration loaded")
else:
    _logger.debug("Taichi not available - no-op bridge")
