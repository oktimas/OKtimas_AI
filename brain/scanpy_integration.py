"""Scanpy integration for OKTIMAS.

Scanpy (BSD License) [1004] — optional Python package bridge with OKTIMAS memory.
https://github.com/scverse/scanpy

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCANPY_AVAILABLE = False
_SCANPY_IMPORT_ERROR = None
try:
    import scanpy  # type: ignore
    _SCANPY_AVAILABLE = True
    _SCANPY_IMPORT_ERROR = None
except BaseException as exc:
    _SCANPY_AVAILABLE = False
    _SCANPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scanpy")
_ENV_REQUIRED = ()


def is_scanpy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCANPY_AVAILABLE


def scanpy_memory_add(text: str, namespace: str = "scanpy") -> str:
    """Store a note in the OKTIMAS memory layer under the Scanpy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scanpy_memory_search(query: str, namespace: str = "scanpy", k: int = 3) -> list:
    """Search OKTIMAS memory for Scanpy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scanpy_get_info() -> dict:
    """Return Scanpy integration info for discovery/registry."""
    info = {
        "name": "Scanpy",
        "repo": "https://github.com/scverse/scanpy",
        "license": "BSD License",
        "package": "scanpy",
        "available": _SCANPY_AVAILABLE,
        "load_error": _SCANPY_IMPORT_ERROR,
        "capabilities": [
            "is_scanpy_available",
            "scanpy_memory_add",
            "scanpy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scanpy_available",
    "scanpy_memory_add",
    "scanpy_memory_search",
    "scanpy_get_info",
]

if _SCANPY_AVAILABLE:
    _logger.info("Scanpy integration loaded")
else:
    _logger.debug("Scanpy not available - no-op bridge")
