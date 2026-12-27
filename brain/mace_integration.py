"""MACE integration for OKTIMAS.

MACE (MIT License) [988] — optional Python package bridge with OKTIMAS memory.
https://github.com/ACEsuit/mace

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MACE_AVAILABLE = False
_MACE_IMPORT_ERROR = None
try:
    import mace  # type: ignore
    _MACE_AVAILABLE = True
    _MACE_IMPORT_ERROR = None
except BaseException as exc:
    _MACE_AVAILABLE = False
    _MACE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mace")
_ENV_REQUIRED = ()


def is_mace_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MACE_AVAILABLE


def mace_memory_add(text: str, namespace: str = "mace") -> str:
    """Store a note in the OKTIMAS memory layer under the MACE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mace_memory_search(query: str, namespace: str = "mace", k: int = 3) -> list:
    """Search OKTIMAS memory for MACE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mace_get_info() -> dict:
    """Return MACE integration info for discovery/registry."""
    info = {
        "name": "MACE",
        "repo": "https://github.com/ACEsuit/mace",
        "license": "MIT License",
        "package": "mace-torch",
        "available": _MACE_AVAILABLE,
        "load_error": _MACE_IMPORT_ERROR,
        "capabilities": [
            "is_mace_available",
            "mace_memory_add",
            "mace_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mace_available",
    "mace_memory_add",
    "mace_memory_search",
    "mace_get_info",
]

if _MACE_AVAILABLE:
    _logger.info("MACE integration loaded")
else:
    _logger.debug("MACE not available - no-op bridge")
