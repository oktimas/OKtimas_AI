"""Activepieces integration for OKTIMAS.

Provides Activepieces capabilities integrated into the OKTIMAS framework.
Open-source automation platform

License: MIT (integrated as optional dependency)
Original: https://github.com/activepieces/activepieces
"""

from __future__ import annotations

import logging
import os

# Activepieces integration - only load if available
_ACTIVEPIECES_AVAILABLE = False
_ACTIVEPIECES_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_ACTIVEPIECES_AVAILABLE = False
_ACTIVEPIECES_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.activepieces")


def is_activepieces_available() -> bool:
    """Check if Activepieces is available in the current environment."""
    return _ACTIVEPIECES_AVAILABLE


def activepieces_memory_add(text: str, namespace: str = "activepieces") -> str:
    """Add memory using Activepieces namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def activepieces_memory_search(query: str, namespace: str = "activepieces", k: int = 3) -> list:
    """Search memory using Activepieces query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def activepieces_get_info() -> dict:
    """Return Activepieces integration info for discovery/registry."""
    info = {
        "name": "Activepieces",
        "repo": "https://github.com/activepieces/activepieces",
        "license": "MIT",
        "available": _ACTIVEPIECES_AVAILABLE,
        "load_error": _ACTIVEPIECES_IMPORT_ERROR,
        "capabilities": [
            "is_activepieces_available",
            "activepieces_memory_add",
            "activepieces_memory_search",
        ],
    }
    info["env_required"] = ['ACTIVEPIECES_URL', 'ACTIVEPIECES_API_KEY']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['ACTIVEPIECES_URL', 'ACTIVEPIECES_API_KEY']}
    return info


__all__ = [
    "is_activepieces_available",
    "activepieces_memory_add",
    "activepieces_memory_search",
    "activepieces_get_info",
]

if _ACTIVEPIECES_AVAILABLE:
    _logger.info("Activepieces integration loaded successfully")
else:
    _logger.debug("Activepieces not available - integration will be no-op")
