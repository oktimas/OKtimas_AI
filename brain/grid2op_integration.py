"""Grid2Op integration for OKTIMAS.

Grid2Op (BSD-3-Clause) [310] — optional Python package bridge with OKTIMAS memory.
https://github.com/Grid2op/grid2op

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GRID2OP_AVAILABLE = False
_GRID2OP_IMPORT_ERROR = None
try:
    import grid2op  # type: ignore
    _GRID2OP_AVAILABLE = True
    _GRID2OP_IMPORT_ERROR = None
except Exception as exc:
    _GRID2OP_AVAILABLE = False
    _GRID2OP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.grid2op")
_ENV_REQUIRED = ()


def is_grid2op_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GRID2OP_AVAILABLE


def grid2op_memory_add(text: str, namespace: str = "grid2op") -> str:
    """Store a note in the OKTIMAS memory layer under the Grid2Op namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grid2op_memory_search(query: str, namespace: str = "grid2op", k: int = 3) -> list:
    """Search OKTIMAS memory for Grid2Op notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grid2op_get_info() -> dict:
    """Return Grid2Op integration info for discovery/registry."""
    info = {
        "name": "Grid2Op",
        "repo": "https://github.com/Grid2op/grid2op",
        "license": "BSD-3-Clause",
        "package": "grid2op",
        "available": _GRID2OP_AVAILABLE,
        "load_error": _GRID2OP_IMPORT_ERROR,
        "capabilities": [
            "is_grid2op_available",
            "grid2op_memory_add",
            "grid2op_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_grid2op_available",
    "grid2op_memory_add",
    "grid2op_memory_search",
    "grid2op_get_info",
]

if _GRID2OP_AVAILABLE:
    _logger.info("Grid2Op integration loaded")
else:
    _logger.debug("Grid2Op not available - no-op bridge")
