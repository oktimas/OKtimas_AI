"""PyVRP integration for OKTIMAS.

VRP solver with hybrid genetic search.
https://github.com/PyVRP/PyVRP

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYVRP_AVAILABLE = False
_PYVRP_IMPORT_ERROR = None
try:
    import pyvrp  # type: ignore
    _PYVRP_AVAILABLE = True
    _PYVRP_IMPORT_ERROR = None
except Exception as exc:
    _PYVRP_AVAILABLE = False
    _PYVRP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyvrp")
_ENV_REQUIRED = ()


def is_pyvrp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYVRP_AVAILABLE


def pyvrp_memory_add(text: str, namespace: str = "pyvrp") -> str:
    """Store a note in the OKTIMAS memory layer under the PyVRP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyvrp_memory_search(query: str, namespace: str = "pyvrp", k: int = 3) -> list:
    """Search OKTIMAS memory for PyVRP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyvrp_get_info() -> dict:
    """Return PyVRP integration info for discovery/registry."""
    info = {
        "name": "PyVRP",
        "repo": "https://github.com/PyVRP/PyVRP",
        "license": "MIT",
        "package": "PyVRP",
        "available": _PYVRP_AVAILABLE,
        "load_error": _PYVRP_IMPORT_ERROR,
        "capabilities": [
            "is_pyvrp_available",
            "pyvrp_memory_add",
            "pyvrp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyvrp_available",
    "pyvrp_memory_add",
    "pyvrp_memory_search",
    "pyvrp_get_info",
]

if _PYVRP_AVAILABLE:
    _logger.info("PyVRP integration loaded")
else:
    _logger.debug("PyVRP not available - no-op bridge")
