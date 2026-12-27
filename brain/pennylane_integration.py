"""PennyLane integration for OKTIMAS.

PennyLane (unverified) [997] — optional Python package bridge with OKTIMAS memory.
https://github.com/PennyLaneAI/pennylane

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PENNYLANE_AVAILABLE = False
_PENNYLANE_IMPORT_ERROR = None
try:
    import pennylane  # type: ignore
    _PENNYLANE_AVAILABLE = True
    _PENNYLANE_IMPORT_ERROR = None
except BaseException as exc:
    _PENNYLANE_AVAILABLE = False
    _PENNYLANE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pennylane")
_ENV_REQUIRED = ()


def is_pennylane_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PENNYLANE_AVAILABLE


def pennylane_memory_add(text: str, namespace: str = "pennylane") -> str:
    """Store a note in the OKTIMAS memory layer under the PennyLane namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pennylane_memory_search(query: str, namespace: str = "pennylane", k: int = 3) -> list:
    """Search OKTIMAS memory for PennyLane notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pennylane_get_info() -> dict:
    """Return PennyLane integration info for discovery/registry."""
    info = {
        "name": "PennyLane",
        "repo": "https://github.com/PennyLaneAI/pennylane",
        "license": "unverified",
        "package": "pennylane",
        "available": _PENNYLANE_AVAILABLE,
        "load_error": _PENNYLANE_IMPORT_ERROR,
        "capabilities": [
            "is_pennylane_available",
            "pennylane_memory_add",
            "pennylane_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pennylane_available",
    "pennylane_memory_add",
    "pennylane_memory_search",
    "pennylane_get_info",
]

if _PENNYLANE_AVAILABLE:
    _logger.info("PennyLane integration loaded")
else:
    _logger.debug("PennyLane not available - no-op bridge")
