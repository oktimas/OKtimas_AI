"""Open3D integration for OKTIMAS.

Open3D (MIT) [306] — optional Python package bridge with OKTIMAS memory.
https://github.com/isl-org/Open3D

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPEN3D_AVAILABLE = False
_OPEN3D_IMPORT_ERROR = None
try:
    import open3d  # type: ignore
    _OPEN3D_AVAILABLE = True
    _OPEN3D_IMPORT_ERROR = None
except Exception as exc:
    _OPEN3D_AVAILABLE = False
    _OPEN3D_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.open3d")
_ENV_REQUIRED = ()


def is_open3d_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPEN3D_AVAILABLE


def open3d_memory_add(text: str, namespace: str = "open3d") -> str:
    """Store a note in the OKTIMAS memory layer under the Open3D namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open3d_memory_search(query: str, namespace: str = "open3d", k: int = 3) -> list:
    """Search OKTIMAS memory for Open3D notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open3d_get_info() -> dict:
    """Return Open3D integration info for discovery/registry."""
    info = {
        "name": "Open3D",
        "repo": "https://github.com/isl-org/Open3D",
        "license": "MIT",
        "package": "open3d",
        "available": _OPEN3D_AVAILABLE,
        "load_error": _OPEN3D_IMPORT_ERROR,
        "capabilities": [
            "is_open3d_available",
            "open3d_memory_add",
            "open3d_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_open3d_available",
    "open3d_memory_add",
    "open3d_memory_search",
    "open3d_get_info",
]

if _OPEN3D_AVAILABLE:
    _logger.info("Open3D integration loaded")
else:
    _logger.debug("Open3D not available - no-op bridge")
