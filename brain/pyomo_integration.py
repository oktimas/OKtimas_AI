"""Pyomo integration for OKTIMAS.

Algebraic optimisation modelling.
https://github.com/Pyomo/pyomo

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYOMO_AVAILABLE = False
_PYOMO_IMPORT_ERROR = None
try:
    import pyomo  # type: ignore
    _PYOMO_AVAILABLE = True
    _PYOMO_IMPORT_ERROR = None
except Exception as exc:
    _PYOMO_AVAILABLE = False
    _PYOMO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyomo")
_ENV_REQUIRED = ()


def is_pyomo_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYOMO_AVAILABLE


def pyomo_memory_add(text: str, namespace: str = "pyomo") -> str:
    """Store a note in the OKTIMAS memory layer under the Pyomo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyomo_memory_search(query: str, namespace: str = "pyomo", k: int = 3) -> list:
    """Search OKTIMAS memory for Pyomo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyomo_get_info() -> dict:
    """Return Pyomo integration info for discovery/registry."""
    info = {
        "name": "Pyomo",
        "repo": "https://github.com/Pyomo/pyomo",
        "license": "BSD-3-Clause",
        "package": "Pyomo",
        "available": _PYOMO_AVAILABLE,
        "load_error": _PYOMO_IMPORT_ERROR,
        "capabilities": [
            "is_pyomo_available",
            "pyomo_memory_add",
            "pyomo_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyomo_available",
    "pyomo_memory_add",
    "pyomo_memory_search",
    "pyomo_get_info",
]

if _PYOMO_AVAILABLE:
    _logger.info("Pyomo integration loaded")
else:
    _logger.debug("Pyomo not available - no-op bridge")
