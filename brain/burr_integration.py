"""Burr integration for OKTIMAS.

Burr (Apache-2.0) [B23] — optional Python package bridge with OKTIMAS memory.
https://github.com/apache/burr

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BURR_AVAILABLE = False
_BURR_IMPORT_ERROR = None
try:
    import burr  # type: ignore
    _BURR_AVAILABLE = True
    _BURR_IMPORT_ERROR = None
except Exception as exc:
    _BURR_AVAILABLE = False
    _BURR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.burr")
_ENV_REQUIRED = ()


def is_burr_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BURR_AVAILABLE


def burr_memory_add(text: str, namespace: str = "burr") -> str:
    """Store a note in the OKTIMAS memory layer under the Burr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def burr_memory_search(query: str, namespace: str = "burr", k: int = 3) -> list:
    """Search OKTIMAS memory for Burr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def burr_get_info() -> dict:
    """Return Burr integration info for discovery/registry."""
    info = {
        "name": "Burr",
        "repo": "https://github.com/apache/burr",
        "license": "Apache-2.0",
        "package": "burr",
        "available": _BURR_AVAILABLE,
        "load_error": _BURR_IMPORT_ERROR,
        "capabilities": [
            "is_burr_available",
            "burr_memory_add",
            "burr_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_burr_available",
    "burr_memory_add",
    "burr_memory_search",
    "burr_get_info",
]

if _BURR_AVAILABLE:
    _logger.info("Burr integration loaded")
else:
    _logger.debug("Burr not available - no-op bridge")
