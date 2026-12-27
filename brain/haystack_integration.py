"""Haystack integration for OKTIMAS.

Provides select Haystack capabilities integrated into the OKTIMAS framework.
Haystack is Deepset AI's framework for building LLM applications with search.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
Original: https://github.com/deepset-ai/haystack
"""

from __future__ import annotations

import logging

# Haystack integration - only load if available
_HAYSTACK_AVAILABLE = False

try:
    from haystack import Document, component
    try:  # Haystack 2.x/3.x API
        from haystack import Pipeline as pipeline
    except Exception:  # Haystack 1.x legacy
        from haystack import pipeline
    _HAYSTACK_AVAILABLE = True
except ImportError:
    _HAYSTACK_AVAILABLE = False

_logger = logging.getLogger("oktimas.haystack")


def is_haystack_available() -> bool:
    """Check if Haystack is available in the current environment."""
    return _HAYSTACK_AVAILABLE


def haystack_get_info() -> dict:
    """Return Haystack integration info for discovery/registry."""
    return {
        "name": "Haystack",
        "repo": "https://github.com/deepset-ai/haystack",
        "license": "Apache-2.0",
        "available": _HAYSTACK_AVAILABLE,
        "capabilities": [
            "is_haystack_available",
            "haystack_memory_add",
            "haystack_memory_search",
        ],
    }


def haystack_memory_add(text: str, namespace: str = "haystack") -> str:
    """Add memory using Haystack format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def haystack_memory_search(query: str, namespace: str = "haystack", k: int = 3) -> list:
    """Search memory using Haystack query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# Export key symbols for easy importing
__all__ = [
    "is_haystack_available",
    "haystack_get_info",
    "haystack_memory_add",
    "haystack_memory_search",
]

# Log integration status
if _HAYSTACK_AVAILABLE:
    _logger.info("Haystack integration loaded successfully")
else:
    _logger.debug("Haystack not available - integration will be no-op")
