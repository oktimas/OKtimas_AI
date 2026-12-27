"""OpenMM integration for OKTIMAS.

OpenMM (Python Software Foundation License (BSD-like)) [976] — optional Python package bridge with OKTIMAS memory.
https://github.com/openmm/openmm

License: Python Software Foundation License (BSD-like). Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENMM_AVAILABLE = False
_OPENMM_IMPORT_ERROR = None
try:
    import openmm  # type: ignore
    _OPENMM_AVAILABLE = True
    _OPENMM_IMPORT_ERROR = None
except BaseException as exc:
    _OPENMM_AVAILABLE = False
    _OPENMM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openmm")
_ENV_REQUIRED = ()


def is_openmm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENMM_AVAILABLE


def openmm_memory_add(text: str, namespace: str = "openmm") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenMM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmm_memory_search(query: str, namespace: str = "openmm", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenMM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmm_get_info() -> dict:
    """Return OpenMM integration info for discovery/registry."""
    info = {
        "name": "OpenMM",
        "repo": "https://github.com/openmm/openmm",
        "license": "Python Software Foundation License (BSD-like)",
        "package": "openmm",
        "available": _OPENMM_AVAILABLE,
        "load_error": _OPENMM_IMPORT_ERROR,
        "capabilities": [
            "is_openmm_available",
            "openmm_memory_add",
            "openmm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openmm_available",
    "openmm_memory_add",
    "openmm_memory_search",
    "openmm_get_info",
]

if _OPENMM_AVAILABLE:
    _logger.info("OpenMM integration loaded")
else:
    _logger.debug("OpenMM not available - no-op bridge")
