"""Cellpose integration for OKTIMAS.

Cellpose (BSD) [1022] — optional Python package bridge with OKTIMAS memory.
https://github.com/MouseLand/cellpose

License: BSD. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CELLPOSE_AVAILABLE = False
_CELLPOSE_IMPORT_ERROR = None
try:
    import cellpose  # type: ignore
    _CELLPOSE_AVAILABLE = True
    _CELLPOSE_IMPORT_ERROR = None
except BaseException as exc:
    _CELLPOSE_AVAILABLE = False
    _CELLPOSE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cellpose")
_ENV_REQUIRED = ()


def is_cellpose_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CELLPOSE_AVAILABLE


def cellpose_memory_add(text: str, namespace: str = "cellpose") -> str:
    """Store a note in the OKTIMAS memory layer under the Cellpose namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cellpose_memory_search(query: str, namespace: str = "cellpose", k: int = 3) -> list:
    """Search OKTIMAS memory for Cellpose notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cellpose_get_info() -> dict:
    """Return Cellpose integration info for discovery/registry."""
    info = {
        "name": "Cellpose",
        "repo": "https://github.com/MouseLand/cellpose",
        "license": "BSD",
        "package": "cellpose",
        "available": _CELLPOSE_AVAILABLE,
        "load_error": _CELLPOSE_IMPORT_ERROR,
        "capabilities": [
            "is_cellpose_available",
            "cellpose_memory_add",
            "cellpose_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cellpose_available",
    "cellpose_memory_add",
    "cellpose_memory_search",
    "cellpose_get_info",
]

if _CELLPOSE_AVAILABLE:
    _logger.info("Cellpose integration loaded")
else:
    _logger.debug("Cellpose not available - no-op bridge")
