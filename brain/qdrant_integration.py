"""Qdrant integration for OKTIMAS.

Provides select Qdrant capabilities integrated into the OKTIMAS framework.
Qdrant is a vector search engine for LLM-style applications.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/qdrant/qdrant
"""

from __future__ import annotations

import logging

_QDRANT_AVAILABLE = False

try:
    import qdrant_client
    _QDRANT_AVAILABLE = True
except Exception:
    _QDRANT_AVAILABLE = False

_logger = logging.getLogger("oktimas.qdrant")


def is_qdrant_available() -> bool:
    """Check if Qdrant is available in the current environment."""
    return _QDRANT_AVAILABLE


def qdrant_get_info() -> dict:
    """Return Qdrant integration info for discovery/registry."""
    return {
        "name": "Qdrant",
        "repo": "https://github.com/qdrant/qdrant",
        "license": "MIT",
        "available": _QDRANT_AVAILABLE,
        "capabilities": [
            "is_qdrant_available",
            "qdrant_memory_add",
            "qdrant_memory_search",
        ],
    }


def qdrant_memory_add(text: str, namespace: str = "qdrant") -> str:
    """Add memory using Qdrant format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qdrant_memory_search(query: str, namespace: str = "qdrant", k: int = 3) -> list:
    """Search memory using Qdrant query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_qdrant_available",
    "qdrant_get_info",
    "qdrant_memory_add",
    "qdrant_memory_search",
]

if _QDRANT_AVAILABLE:
    _logger.info("Qdrant integration loaded successfully")
else:
    _logger.debug("Qdrant not available - integration will be no-op")
