"""VTK integration for OKTIMAS.

VTK (BSD) [890] — optional Python package bridge with OKTIMAS memory.
https://github.com/Kitware/VTK

License: BSD. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VTK_AVAILABLE = False
_VTK_IMPORT_ERROR = None
try:
    import vtk  # type: ignore
    _VTK_AVAILABLE = True
    _VTK_IMPORT_ERROR = None
except BaseException as exc:
    _VTK_AVAILABLE = False
    _VTK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.vtk")
_ENV_REQUIRED = ()


def is_vtk_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VTK_AVAILABLE


def vtk_memory_add(text: str, namespace: str = "vtk") -> str:
    """Store a note in the OKTIMAS memory layer under the VTK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vtk_memory_search(query: str, namespace: str = "vtk", k: int = 3) -> list:
    """Search OKTIMAS memory for VTK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vtk_get_info() -> dict:
    """Return VTK integration info for discovery/registry."""
    info = {
        "name": "VTK",
        "repo": "https://github.com/Kitware/VTK",
        "license": "BSD",
        "package": "vtk",
        "available": _VTK_AVAILABLE,
        "load_error": _VTK_IMPORT_ERROR,
        "capabilities": [
            "is_vtk_available",
            "vtk_memory_add",
            "vtk_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_vtk_available",
    "vtk_memory_add",
    "vtk_memory_search",
    "vtk_get_info",
]

if _VTK_AVAILABLE:
    _logger.info("VTK integration loaded")
else:
    _logger.debug("VTK not available - no-op bridge")
