"""AiiDA integration for OKTIMAS.

Provenance-tracked workflow engine.
https://github.com/aiidateam/aiida-core

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AIIDA_AVAILABLE = False
_AIIDA_IMPORT_ERROR = None
try:
    import aiida  # type: ignore
    _AIIDA_AVAILABLE = True
    _AIIDA_IMPORT_ERROR = None
except Exception as exc:
    _AIIDA_AVAILABLE = False
    _AIIDA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.aiida")
_ENV_REQUIRED = ()


def is_aiida_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AIIDA_AVAILABLE


def aiida_memory_add(text: str, namespace: str = "aiida") -> str:
    """Store a note in the OKTIMAS memory layer under the AiiDA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aiida_memory_search(query: str, namespace: str = "aiida", k: int = 3) -> list:
    """Search OKTIMAS memory for AiiDA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aiida_get_info() -> dict:
    """Return AiiDA integration info for discovery/registry."""
    info = {
        "name": "AiiDA",
        "repo": "https://github.com/aiidateam/aiida-core",
        "license": "MIT",
        "package": "aiida-core",
        "available": _AIIDA_AVAILABLE,
        "load_error": _AIIDA_IMPORT_ERROR,
        "capabilities": [
            "is_aiida_available",
            "aiida_memory_add",
            "aiida_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_aiida_available",
    "aiida_memory_add",
    "aiida_memory_search",
    "aiida_get_info",
]

if _AIIDA_AVAILABLE:
    _logger.info("AiiDA integration loaded")
else:
    _logger.debug("AiiDA not available - no-op bridge")
