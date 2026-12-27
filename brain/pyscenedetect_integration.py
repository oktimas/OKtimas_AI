"""Breakthrough/PySceneDetect integration for OKTIMAS.

Breakthrough/PySceneDetect (unverified) [1084] — optional Python package bridge with OKTIMAS memory.
https://github.com/Breakthrough/PySceneDetect

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYSCENEDETECT_AVAILABLE = False
_PYSCENEDETECT_IMPORT_ERROR = None
try:
    import scenedetect  # type: ignore
    _PYSCENEDETECT_AVAILABLE = True
    _PYSCENEDETECT_IMPORT_ERROR = None
except BaseException as exc:
    _PYSCENEDETECT_AVAILABLE = False
    _PYSCENEDETECT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyscenedetect")
_ENV_REQUIRED = ()


def is_pyscenedetect_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYSCENEDETECT_AVAILABLE


def pyscenedetect_memory_add(text: str, namespace: str = "pyscenedetect") -> str:
    """Store a note in the OKTIMAS memory layer under the Breakthrough/PySceneDetect namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyscenedetect_memory_search(query: str, namespace: str = "pyscenedetect", k: int = 3) -> list:
    """Search OKTIMAS memory for Breakthrough/PySceneDetect notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyscenedetect_get_info() -> dict:
    """Return Breakthrough/PySceneDetect integration info for discovery/registry."""
    info = {
        "name": "Breakthrough/PySceneDetect",
        "repo": "https://github.com/Breakthrough/PySceneDetect",
        "license": "unverified",
        "package": "scenedetect",
        "available": _PYSCENEDETECT_AVAILABLE,
        "load_error": _PYSCENEDETECT_IMPORT_ERROR,
        "capabilities": [
            "is_pyscenedetect_available",
            "pyscenedetect_memory_add",
            "pyscenedetect_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyscenedetect_available",
    "pyscenedetect_memory_add",
    "pyscenedetect_memory_search",
    "pyscenedetect_get_info",
]

if _PYSCENEDETECT_AVAILABLE:
    _logger.info("Breakthrough/PySceneDetect integration loaded")
else:
    _logger.debug("Breakthrough/PySceneDetect not available - no-op bridge")
