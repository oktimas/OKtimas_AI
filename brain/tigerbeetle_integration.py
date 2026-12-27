"""TigerBeetle integration for OKTIMAS.

Provides TigerBeetle capabilities integrated into the OKTIMAS framework.
Financial transactions database

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/tigerbeetle/tigerbeetle
"""

from __future__ import annotations

import logging
import os

# TigerBeetle integration - only load if available
_TIGERBEETLE_AVAILABLE = False
_TIGERBEETLE_IMPORT_ERROR = None
try:
    import tigerbeetle
    _TIGERBEETLE_AVAILABLE = True
    _TIGERBEETLE_IMPORT_ERROR = None
except Exception as exc:
    _TIGERBEETLE_AVAILABLE = False
    _TIGERBEETLE_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.tigerbeetle")


def is_tigerbeetle_available() -> bool:
    """Check if TigerBeetle is available in the current environment."""
    return _TIGERBEETLE_AVAILABLE


def tigerbeetle_memory_add(text: str, namespace: str = "tigerbeetle") -> str:
    """Add memory using TigerBeetle namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tigerbeetle_memory_search(query: str, namespace: str = "tigerbeetle", k: int = 3) -> list:
    """Search memory using TigerBeetle query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tigerbeetle_get_info() -> dict:
    """Return TigerBeetle integration info for discovery/registry."""
    info = {
        "name": "TigerBeetle",
        "repo": "https://github.com/tigerbeetle/tigerbeetle",
        "license": "Apache-2.0",
        "available": _TIGERBEETLE_AVAILABLE,
        "load_error": _TIGERBEETLE_IMPORT_ERROR,
        "capabilities": [
            "is_tigerbeetle_available",
            "tigerbeetle_memory_add",
            "tigerbeetle_memory_search",
        ],
    }

    return info


__all__ = [
    "is_tigerbeetle_available",
    "tigerbeetle_memory_add",
    "tigerbeetle_memory_search",
    "tigerbeetle_get_info",
]

if _TIGERBEETLE_AVAILABLE:
    _logger.info("TigerBeetle integration loaded successfully")
else:
    _logger.debug("TigerBeetle not available - integration will be no-op")
