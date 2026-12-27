"""anaStruct integration for OKTIMAS.

anaStruct (GPL-3.0-or-later) [893] — optional Python package bridge with OKTIMAS memory.
https://github.com/anastruct/anaStruct

License: GPL-3.0-or-later. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ANASTRUCT_AVAILABLE = False
_ANASTRUCT_IMPORT_ERROR = None
try:
    import anastruct  # type: ignore
    _ANASTRUCT_AVAILABLE = True
    _ANASTRUCT_IMPORT_ERROR = None
except BaseException as exc:
    _ANASTRUCT_AVAILABLE = False
    _ANASTRUCT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.anastruct")
_ENV_REQUIRED = ()


def is_anastruct_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ANASTRUCT_AVAILABLE


def anastruct_memory_add(text: str, namespace: str = "anastruct") -> str:
    """Store a note in the OKTIMAS memory layer under the anaStruct namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anastruct_memory_search(query: str, namespace: str = "anastruct", k: int = 3) -> list:
    """Search OKTIMAS memory for anaStruct notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anastruct_get_info() -> dict:
    """Return anaStruct integration info for discovery/registry."""
    info = {
        "name": "anaStruct",
        "repo": "https://github.com/anastruct/anaStruct",
        "license": "GPL-3.0-or-later",
        "package": "anastruct",
        "available": _ANASTRUCT_AVAILABLE,
        "load_error": _ANASTRUCT_IMPORT_ERROR,
        "capabilities": [
            "is_anastruct_available",
            "anastruct_memory_add",
            "anastruct_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_anastruct_available",
    "anastruct_memory_add",
    "anastruct_memory_search",
    "anastruct_get_info",
]

if _ANASTRUCT_AVAILABLE:
    _logger.info("anaStruct integration loaded")
else:
    _logger.debug("anaStruct not available - no-op bridge")
