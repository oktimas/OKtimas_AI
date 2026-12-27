"""
CAMEL-AI integration for OKTIMAS.

Provides select CAMEL-AI capabilities integrated into the OKTIMAS framework.
CAMEL-AI is a framework for building communicative agents for LLM society
simulation with role-playing and multi-agent collaboration.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
Original: https://github.com/camel-ai/camel
"""

from __future__ import annotations

import logging

# CAMEL-AI integration - only load if available
_CAMEL_AI_AVAILABLE = False

try:
    import camel  # camel-ai
    _CAMEL_AI_AVAILABLE = True
except Exception:
    camel = None

_logger = logging.getLogger("oktimas.camel_ai")


def is_camel_ai_available() -> bool:
    """Check if CAMEL-AI is available in the current environment."""
    return _CAMEL_AI_AVAILABLE


def camel_ai_get_info() -> dict:
    """Return CAMEL-AI integration info for discovery/registry."""
    return {
        "name": "CAMEL-AI",
        "repo": "https://github.com/camel-ai/camel",
        "license": "Apache-2.0",
        "available": _CAMEL_AI_AVAILABLE,
        "capabilities": [
            "is_camel_ai_available",
            "camel_ai_memory_add",
            "camel_ai_memory_search",
        ],
    }


def camel_ai_memory_add(text: str, namespace: str = "camel_ai") -> str:
    """Add memory using CAMEL-AI format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camel_ai_memory_search(query: str, namespace: str = "camel_ai", k: int = 3) -> list:
    """Search memory using CAMEL-AI query format, using OKTIMAS memory layer."""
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
    "is_camel_ai_available",
    "camel_ai_get_info",
    "camel_ai_memory_add",
    "camel_ai_memory_search",
]

# Log integration status
if _CAMEL_AI_AVAILABLE:
    _logger.info("CAMEL-AI integration loaded successfully")
else:
    _logger.debug("CAMEL-AI not available - integration will be no-op")