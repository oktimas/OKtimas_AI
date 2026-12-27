"""Maybe integration for OKTIMAS.

Provides Maybe capabilities integrated into the OKTIMAS framework.
Personal finance OS

License: AGPL-3.0 (integrated as optional dependency)
Original: https://github.com/maybe-finance/maybe
"""

from __future__ import annotations

import logging
import os

# Maybe integration - only load if available
_MAYBE_AVAILABLE = False
_MAYBE_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_MAYBE_AVAILABLE = False
_MAYBE_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.maybe")


def is_maybe_available() -> bool:
    """Check if Maybe is available in the current environment."""
    return _MAYBE_AVAILABLE


def maybe_memory_add(text: str, namespace: str = "maybe") -> str:
    """Add memory using Maybe namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maybe_memory_search(query: str, namespace: str = "maybe", k: int = 3) -> list:
    """Search memory using Maybe query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maybe_get_info() -> dict:
    """Return Maybe integration info for discovery/registry."""
    info = {
        "name": "Maybe",
        "repo": "https://github.com/maybe-finance/maybe",
        "license": "AGPL-3.0",
        "available": _MAYBE_AVAILABLE,
        "load_error": _MAYBE_IMPORT_ERROR,
        "capabilities": [
            "is_maybe_available",
            "maybe_memory_add",
            "maybe_memory_search",
        ],
    }
    info["env_required"] = ['MAYBE_URL', 'MAYBE_API_KEY']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['MAYBE_URL', 'MAYBE_API_KEY']}
    return info


__all__ = [
    "is_maybe_available",
    "maybe_memory_add",
    "maybe_memory_search",
    "maybe_get_info",
]

if _MAYBE_AVAILABLE:
    _logger.info("Maybe integration loaded successfully")
else:
    _logger.debug("Maybe not available - integration will be no-op")
