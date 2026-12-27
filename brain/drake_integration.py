"""Drake integration for OKTIMAS.

Model-based robotics toolbox.
https://github.com/RobotLocomotion/drake

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DRAKE_AVAILABLE = False
_DRAKE_IMPORT_ERROR = None
try:
    import pydrake  # type: ignore
    _DRAKE_AVAILABLE = True
    _DRAKE_IMPORT_ERROR = None
except Exception as exc:
    _DRAKE_AVAILABLE = False
    _DRAKE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.drake")
_ENV_REQUIRED = ()


def is_drake_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DRAKE_AVAILABLE


def drake_memory_add(text: str, namespace: str = "drake") -> str:
    """Store a note in the OKTIMAS memory layer under the Drake namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def drake_memory_search(query: str, namespace: str = "drake", k: int = 3) -> list:
    """Search OKTIMAS memory for Drake notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def drake_get_info() -> dict:
    """Return Drake integration info for discovery/registry."""
    info = {
        "name": "Drake",
        "repo": "https://github.com/RobotLocomotion/drake",
        "license": "BSD-3-Clause",
        "package": "drake",
        "available": _DRAKE_AVAILABLE,
        "load_error": _DRAKE_IMPORT_ERROR,
        "capabilities": [
            "is_drake_available",
            "drake_memory_add",
            "drake_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_drake_available",
    "drake_memory_add",
    "drake_memory_search",
    "drake_get_info",
]

if _DRAKE_AVAILABLE:
    _logger.info("Drake integration loaded")
else:
    _logger.debug("Drake not available - no-op bridge")
