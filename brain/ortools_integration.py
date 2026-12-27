"""OR-Tools integration for OKTIMAS.

CP-SAT and routing solvers.
https://github.com/google/or-tools

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ORTOOLS_AVAILABLE = False
_ORTOOLS_IMPORT_ERROR = None
try:
    import ortools  # type: ignore
    _ORTOOLS_AVAILABLE = True
    _ORTOOLS_IMPORT_ERROR = None
except Exception as exc:
    _ORTOOLS_AVAILABLE = False
    _ORTOOLS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ortools")
_ENV_REQUIRED = ()


def is_ortools_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ORTOOLS_AVAILABLE


def ortools_memory_add(text: str, namespace: str = "ortools") -> str:
    """Store a note in the OKTIMAS memory layer under the OR-Tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ortools_memory_search(query: str, namespace: str = "ortools", k: int = 3) -> list:
    """Search OKTIMAS memory for OR-Tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ortools_get_info() -> dict:
    """Return OR-Tools integration info for discovery/registry."""
    info = {
        "name": "OR-Tools",
        "repo": "https://github.com/google/or-tools",
        "license": "Apache-2.0",
        "package": "ortools",
        "available": _ORTOOLS_AVAILABLE,
        "load_error": _ORTOOLS_IMPORT_ERROR,
        "capabilities": [
            "is_ortools_available",
            "ortools_memory_add",
            "ortools_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ortools_available",
    "ortools_memory_add",
    "ortools_memory_search",
    "ortools_get_info",
]

if _ORTOOLS_AVAILABLE:
    _logger.info("OR-Tools integration loaded")
else:
    _logger.debug("OR-Tools not available - no-op bridge")
