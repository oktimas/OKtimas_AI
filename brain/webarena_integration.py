"""WebArena integration for OKTIMAS.

Provides WebArena capabilities integrated into the OKTIMAS framework.
Web agent benchmark environment

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/web-arena-x/webarena
"""

from __future__ import annotations

import logging
import os

# WebArena integration - only load if available
_WEBARENA_AVAILABLE = False
_WEBARENA_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_WEBARENA_AVAILABLE = False
_WEBARENA_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.webarena")


def is_webarena_available() -> bool:
    """Check if WebArena is available in the current environment."""
    return _WEBARENA_AVAILABLE


def webarena_memory_add(text: str, namespace: str = "webarena") -> str:
    """Add memory using WebArena namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webarena_memory_search(query: str, namespace: str = "webarena", k: int = 3) -> list:
    """Search memory using WebArena query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webarena_get_info() -> dict:
    """Return WebArena integration info for discovery/registry."""
    info = {
        "name": "WebArena",
        "repo": "https://github.com/web-arena-x/webarena",
        "license": "Apache-2.0",
        "available": _WEBARENA_AVAILABLE,
        "load_error": _WEBARENA_IMPORT_ERROR,
        "capabilities": [
            "is_webarena_available",
            "webarena_memory_add",
            "webarena_memory_search",
        ],
    }

    return info


__all__ = [
    "is_webarena_available",
    "webarena_memory_add",
    "webarena_memory_search",
    "webarena_get_info",
]

if _WEBARENA_AVAILABLE:
    _logger.info("WebArena integration loaded successfully")
else:
    _logger.debug("WebArena not available - integration will be no-op")
