"""GridCal integration for OKTIMAS.

GridCal (MPL2) [819] — optional Python package bridge with OKTIMAS memory.
https://github.com/SanPen/VeraGrid

License: MPL2. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GRIDCAL_AVAILABLE = False
_GRIDCAL_IMPORT_ERROR = None
try:
    import gridcal  # type: ignore
    _GRIDCAL_AVAILABLE = True
    _GRIDCAL_IMPORT_ERROR = None
except BaseException as exc:
    _GRIDCAL_AVAILABLE = False
    _GRIDCAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gridcal")
_ENV_REQUIRED = ()


def is_gridcal_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GRIDCAL_AVAILABLE


def gridcal_memory_add(text: str, namespace: str = "gridcal") -> str:
    """Store a note in the OKTIMAS memory layer under the GridCal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gridcal_memory_search(query: str, namespace: str = "gridcal", k: int = 3) -> list:
    """Search OKTIMAS memory for GridCal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gridcal_get_info() -> dict:
    """Return GridCal integration info for discovery/registry."""
    info = {
        "name": "GridCal",
        "repo": "https://github.com/SanPen/VeraGrid",
        "license": "MPL2",
        "package": "GridCal",
        "available": _GRIDCAL_AVAILABLE,
        "load_error": _GRIDCAL_IMPORT_ERROR,
        "capabilities": [
            "is_gridcal_available",
            "gridcal_memory_add",
            "gridcal_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gridcal_available",
    "gridcal_memory_add",
    "gridcal_memory_search",
    "gridcal_get_info",
]

if _GRIDCAL_AVAILABLE:
    _logger.info("GridCal integration loaded")
else:
    _logger.debug("GridCal not available - no-op bridge")
