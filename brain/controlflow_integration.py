"""ControlFlow integration for OKTIMAS.

ControlFlow (Apache-2.0) [B22] — optional Python package bridge with OKTIMAS memory.
https://github.com/PrefectHQ/ControlFlow

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CONTROLFLOW_AVAILABLE = False
_CONTROLFLOW_IMPORT_ERROR = None
try:
    import controlflow  # type: ignore
    _CONTROLFLOW_AVAILABLE = True
    _CONTROLFLOW_IMPORT_ERROR = None
except Exception as exc:
    _CONTROLFLOW_AVAILABLE = False
    _CONTROLFLOW_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.controlflow")
_ENV_REQUIRED = ()


def is_controlflow_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CONTROLFLOW_AVAILABLE


def controlflow_memory_add(text: str, namespace: str = "controlflow") -> str:
    """Store a note in the OKTIMAS memory layer under the ControlFlow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def controlflow_memory_search(query: str, namespace: str = "controlflow", k: int = 3) -> list:
    """Search OKTIMAS memory for ControlFlow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def controlflow_get_info() -> dict:
    """Return ControlFlow integration info for discovery/registry."""
    info = {
        "name": "ControlFlow",
        "repo": "https://github.com/PrefectHQ/ControlFlow",
        "license": "Apache-2.0",
        "package": "controlflow",
        "available": _CONTROLFLOW_AVAILABLE,
        "load_error": _CONTROLFLOW_IMPORT_ERROR,
        "capabilities": [
            "is_controlflow_available",
            "controlflow_memory_add",
            "controlflow_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_controlflow_available",
    "controlflow_memory_add",
    "controlflow_memory_search",
    "controlflow_get_info",
]

if _CONTROLFLOW_AVAILABLE:
    _logger.info("ControlFlow integration loaded")
else:
    _logger.debug("ControlFlow not available - no-op bridge")
