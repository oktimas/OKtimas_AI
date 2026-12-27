"""OpenBB integration for OKTIMAS.

Provides OpenBB capabilities integrated into the OKTIMAS framework.
Open-source investment research platform

License: AGPL-3.0 (integrated as optional dependency)
Original: https://github.com/OpenBB-finance/OpenBB
"""

from __future__ import annotations

import logging
import os

# OpenBB integration - only load if available
_OPENBB_AVAILABLE = False
_OPENBB_IMPORT_ERROR = None
try:
    import openbb
    _OPENBB_AVAILABLE = True
    _OPENBB_IMPORT_ERROR = None
except Exception as exc:
    _OPENBB_AVAILABLE = False
    _OPENBB_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.openbb")


def is_openbb_available() -> bool:
    """Check if OpenBB is available in the current environment."""
    return _OPENBB_AVAILABLE


def openbb_memory_add(text: str, namespace: str = "openbb") -> str:
    """Add memory using OpenBB namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openbb_memory_search(query: str, namespace: str = "openbb", k: int = 3) -> list:
    """Search memory using OpenBB query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openbb_get_info() -> dict:
    """Return OpenBB integration info for discovery/registry."""
    info = {
        "name": "OpenBB",
        "repo": "https://github.com/OpenBB-finance/OpenBB",
        "license": "AGPL-3.0",
        "available": _OPENBB_AVAILABLE,
        "load_error": _OPENBB_IMPORT_ERROR,
        "capabilities": [
            "is_openbb_available",
            "openbb_memory_add",
            "openbb_memory_search",
        ],
    }

    return info


__all__ = [
    "is_openbb_available",
    "openbb_memory_add",
    "openbb_memory_search",
    "openbb_get_info",
]

if _OPENBB_AVAILABLE:
    _logger.info("OpenBB integration loaded successfully")
else:
    _logger.debug("OpenBB not available - integration will be no-op")
