"""Timefold Solver integration for OKTIMAS.

Constraint solver (Python bindings).
https://github.com/TimefoldAI/timefold-solver

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TIMEFOLD_AVAILABLE = False
_TIMEFOLD_IMPORT_ERROR = None
try:
    import timefold  # type: ignore
    _TIMEFOLD_AVAILABLE = True
    _TIMEFOLD_IMPORT_ERROR = None
except Exception as exc:
    _TIMEFOLD_AVAILABLE = False
    _TIMEFOLD_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.timefold")
_ENV_REQUIRED = ()


def is_timefold_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TIMEFOLD_AVAILABLE


def timefold_memory_add(text: str, namespace: str = "timefold") -> str:
    """Store a note in the OKTIMAS memory layer under the Timefold Solver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def timefold_memory_search(query: str, namespace: str = "timefold", k: int = 3) -> list:
    """Search OKTIMAS memory for Timefold Solver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def timefold_get_info() -> dict:
    """Return Timefold Solver integration info for discovery/registry."""
    info = {
        "name": "Timefold Solver",
        "repo": "https://github.com/TimefoldAI/timefold-solver",
        "license": "Apache-2.0",
        "package": "timefold-solver",
        "available": _TIMEFOLD_AVAILABLE,
        "load_error": _TIMEFOLD_IMPORT_ERROR,
        "capabilities": [
            "is_timefold_available",
            "timefold_memory_add",
            "timefold_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_timefold_available",
    "timefold_memory_add",
    "timefold_memory_search",
    "timefold_get_info",
]

if _TIMEFOLD_AVAILABLE:
    _logger.info("Timefold Solver integration loaded")
else:
    _logger.debug("Timefold Solver not available - no-op bridge")
