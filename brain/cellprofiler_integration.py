"""CellProfiler integration for OKTIMAS.

CellProfiler (BSD) [1021] — optional Python package bridge with OKTIMAS memory.
https://github.com/CellProfiler/CellProfiler

License: BSD. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CELLPROFILER_AVAILABLE = False
_CELLPROFILER_IMPORT_ERROR = None
try:
    import cellprofiler  # type: ignore
    _CELLPROFILER_AVAILABLE = True
    _CELLPROFILER_IMPORT_ERROR = None
except BaseException as exc:
    _CELLPROFILER_AVAILABLE = False
    _CELLPROFILER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cellprofiler")
_ENV_REQUIRED = ()


def is_cellprofiler_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CELLPROFILER_AVAILABLE


def cellprofiler_memory_add(text: str, namespace: str = "cellprofiler") -> str:
    """Store a note in the OKTIMAS memory layer under the CellProfiler namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cellprofiler_memory_search(query: str, namespace: str = "cellprofiler", k: int = 3) -> list:
    """Search OKTIMAS memory for CellProfiler notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cellprofiler_get_info() -> dict:
    """Return CellProfiler integration info for discovery/registry."""
    info = {
        "name": "CellProfiler",
        "repo": "https://github.com/CellProfiler/CellProfiler",
        "license": "BSD",
        "package": "CellProfiler",
        "available": _CELLPROFILER_AVAILABLE,
        "load_error": _CELLPROFILER_IMPORT_ERROR,
        "capabilities": [
            "is_cellprofiler_available",
            "cellprofiler_memory_add",
            "cellprofiler_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cellprofiler_available",
    "cellprofiler_memory_add",
    "cellprofiler_memory_search",
    "cellprofiler_get_info",
]

if _CELLPROFILER_AVAILABLE:
    _logger.info("CellProfiler integration loaded")
else:
    _logger.debug("CellProfiler not available - no-op bridge")
