"""Cognee integration for OKTIMAS.

Provides Cognee capabilities integrated into the OKTIMAS framework.
Knowledge engine for AI memory

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/topoteretes/cognee
"""

from __future__ import annotations

import logging
import os

# Cognee integration - only load if available
_COGNEE_AVAILABLE = False
_COGNEE_IMPORT_ERROR = None
try:
    import cognee
    _COGNEE_AVAILABLE = True
    _COGNEE_IMPORT_ERROR = None
except Exception as exc:
    _COGNEE_AVAILABLE = False
    _COGNEE_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.cognee")


def is_cognee_available() -> bool:
    """Check if Cognee is available in the current environment."""
    return _COGNEE_AVAILABLE


def cognee_memory_add(text: str, namespace: str = "cognee") -> str:
    """Add memory using Cognee namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cognee_memory_search(query: str, namespace: str = "cognee", k: int = 3) -> list:
    """Search memory using Cognee query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cognee_get_info() -> dict:
    """Return Cognee integration info for discovery/registry."""
    info = {
        "name": "Cognee",
        "repo": "https://github.com/topoteretes/cognee",
        "license": "Apache-2.0",
        "available": _COGNEE_AVAILABLE,
        "load_error": _COGNEE_IMPORT_ERROR,
        "capabilities": [
            "is_cognee_available",
            "cognee_memory_add",
            "cognee_memory_search",
        ],
    }

    return info


__all__ = [
    "is_cognee_available",
    "cognee_memory_add",
    "cognee_memory_search",
    "cognee_get_info",
]

if _COGNEE_AVAILABLE:
    _logger.info("Cognee integration loaded successfully")
else:
    _logger.debug("Cognee not available - integration will be no-op")
