"""FLAML integration for OKTIMAS.

FLAML (MIT) [B345] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/FLAML

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FLAML_AVAILABLE = False
_FLAML_IMPORT_ERROR = None
try:
    import flaml  # type: ignore
    _FLAML_AVAILABLE = True
    _FLAML_IMPORT_ERROR = None
except Exception as exc:
    _FLAML_AVAILABLE = False
    _FLAML_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.flaml")
_ENV_REQUIRED = ()


def is_flaml_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FLAML_AVAILABLE


def flaml_memory_add(text: str, namespace: str = "flaml") -> str:
    """Store a note in the OKTIMAS memory layer under the FLAML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flaml_memory_search(query: str, namespace: str = "flaml", k: int = 3) -> list:
    """Search OKTIMAS memory for FLAML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flaml_get_info() -> dict:
    """Return FLAML integration info for discovery/registry."""
    info = {
        "name": "FLAML",
        "repo": "https://github.com/microsoft/FLAML",
        "license": "MIT",
        "package": "flaml",
        "available": _FLAML_AVAILABLE,
        "load_error": _FLAML_IMPORT_ERROR,
        "capabilities": [
            "is_flaml_available",
            "flaml_memory_add",
            "flaml_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_flaml_available",
    "flaml_memory_add",
    "flaml_memory_search",
    "flaml_get_info",
]

if _FLAML_AVAILABLE:
    _logger.info("FLAML integration loaded")
else:
    _logger.debug("FLAML not available - no-op bridge")
