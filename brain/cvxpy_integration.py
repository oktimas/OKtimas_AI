"""CVXPY integration for OKTIMAS.

Convex optimisation modelling.
https://github.com/cvxpy/cvxpy

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CVXPY_AVAILABLE = False
_CVXPY_IMPORT_ERROR = None
try:
    import cvxpy  # type: ignore
    _CVXPY_AVAILABLE = True
    _CVXPY_IMPORT_ERROR = None
except Exception as exc:
    _CVXPY_AVAILABLE = False
    _CVXPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cvxpy")
_ENV_REQUIRED = ()


def is_cvxpy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CVXPY_AVAILABLE


def cvxpy_memory_add(text: str, namespace: str = "cvxpy") -> str:
    """Store a note in the OKTIMAS memory layer under the CVXPY namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cvxpy_memory_search(query: str, namespace: str = "cvxpy", k: int = 3) -> list:
    """Search OKTIMAS memory for CVXPY notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cvxpy_get_info() -> dict:
    """Return CVXPY integration info for discovery/registry."""
    info = {
        "name": "CVXPY",
        "repo": "https://github.com/cvxpy/cvxpy",
        "license": "Apache-2.0",
        "package": "cvxpy",
        "available": _CVXPY_AVAILABLE,
        "load_error": _CVXPY_IMPORT_ERROR,
        "capabilities": [
            "is_cvxpy_available",
            "cvxpy_memory_add",
            "cvxpy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cvxpy_available",
    "cvxpy_memory_add",
    "cvxpy_memory_search",
    "cvxpy_get_info",
]

if _CVXPY_AVAILABLE:
    _logger.info("CVXPY integration loaded")
else:
    _logger.debug("CVXPY not available - no-op bridge")
