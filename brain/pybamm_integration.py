"""PyBaMM integration for OKTIMAS.

PyBaMM (BSD License) [826] — optional Python package bridge with OKTIMAS memory.
https://github.com/pybamm-team/PyBaMM

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYBAMM_AVAILABLE = False
_PYBAMM_IMPORT_ERROR = None
try:
    import pybamm  # type: ignore
    _PYBAMM_AVAILABLE = True
    _PYBAMM_IMPORT_ERROR = None
except BaseException as exc:
    _PYBAMM_AVAILABLE = False
    _PYBAMM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pybamm")
_ENV_REQUIRED = ()


def is_pybamm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYBAMM_AVAILABLE


def pybamm_memory_add(text: str, namespace: str = "pybamm") -> str:
    """Store a note in the OKTIMAS memory layer under the PyBaMM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pybamm_memory_search(query: str, namespace: str = "pybamm", k: int = 3) -> list:
    """Search OKTIMAS memory for PyBaMM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pybamm_get_info() -> dict:
    """Return PyBaMM integration info for discovery/registry."""
    info = {
        "name": "PyBaMM",
        "repo": "https://github.com/pybamm-team/PyBaMM",
        "license": "BSD License",
        "package": "pybamm",
        "available": _PYBAMM_AVAILABLE,
        "load_error": _PYBAMM_IMPORT_ERROR,
        "capabilities": [
            "is_pybamm_available",
            "pybamm_memory_add",
            "pybamm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pybamm_available",
    "pybamm_memory_add",
    "pybamm_memory_search",
    "pybamm_get_info",
]

if _PYBAMM_AVAILABLE:
    _logger.info("PyBaMM integration loaded")
else:
    _logger.debug("PyBaMM not available - no-op bridge")
