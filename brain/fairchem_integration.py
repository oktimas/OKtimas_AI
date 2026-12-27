"""FAIR Chemistry integration for OKTIMAS.

FAIR Chemistry (MIT License) [991] — optional Python package bridge with OKTIMAS memory.
https://github.com/facebookresearch/fairchem

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FAIRCHEM_AVAILABLE = False
_FAIRCHEM_IMPORT_ERROR = None
try:
    import fairchem  # type: ignore
    _FAIRCHEM_AVAILABLE = True
    _FAIRCHEM_IMPORT_ERROR = None
except BaseException as exc:
    _FAIRCHEM_AVAILABLE = False
    _FAIRCHEM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fairchem")
_ENV_REQUIRED = ()


def is_fairchem_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FAIRCHEM_AVAILABLE


def fairchem_memory_add(text: str, namespace: str = "fairchem") -> str:
    """Store a note in the OKTIMAS memory layer under the FAIR Chemistry namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fairchem_memory_search(query: str, namespace: str = "fairchem", k: int = 3) -> list:
    """Search OKTIMAS memory for FAIR Chemistry notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fairchem_get_info() -> dict:
    """Return FAIR Chemistry integration info for discovery/registry."""
    info = {
        "name": "FAIR Chemistry",
        "repo": "https://github.com/facebookresearch/fairchem",
        "license": "MIT License",
        "package": "fairchem-core",
        "available": _FAIRCHEM_AVAILABLE,
        "load_error": _FAIRCHEM_IMPORT_ERROR,
        "capabilities": [
            "is_fairchem_available",
            "fairchem_memory_add",
            "fairchem_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fairchem_available",
    "fairchem_memory_add",
    "fairchem_memory_search",
    "fairchem_get_info",
]

if _FAIRCHEM_AVAILABLE:
    _logger.info("FAIR Chemistry integration loaded")
else:
    _logger.debug("FAIR Chemistry not available - no-op bridge")
