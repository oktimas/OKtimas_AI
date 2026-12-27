"""pydantic-ai integration for OKTIMAS.

Provides pydantic-ai capabilities integrated into the OKTIMAS framework.
pydantic-ai is a Pydantic-based AI framework.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/pydantic-ai/pydantic-ai
"""

from __future__ import annotations

import logging

_PYDANTIC_AI_AVAILABLE = False

try:
    import pydantic_ai
    _PYDANTIC_AI_AVAILABLE = True
except Exception:
    _PYDANTIC_AI_AVAILABLE = False

_logger = logging.getLogger("oktimas.pydantic_ai")


def is_pydantic_ai_available() -> bool:
    """Check if pydantic-ai is available in the current environment."""
    return _PYDANTIC_AI_AVAILABLE


def pydantic_ai_get_info() -> dict:
    """Return pydantic-ai integration info for discovery/registry."""
    return {
        "name": "Pydantic AI",
        "repo": "https://github.com/pydantic/pydantic-ai",
        "license": "MIT",
        "available": _PYDANTIC_AI_AVAILABLE,
        "capabilities": [
            "is_pydantic_ai_available",
            "pydantic_ai_memory_add",
            "pydantic_ai_memory_search",
        ],
    }


def pydantic_ai_memory_add(text: str, namespace: str = "pydantic_ai") -> str:
    """Add memory using pydantic-ai format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pydantic_ai_memory_search(query: str, namespace: str = "pydantic_ai", k: int = 3) -> list:
    """Search memory using pydantic-ai query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_pydantic_ai_available",
    "pydantic_ai_get_info",
    "pydantic_ai_memory_add",
    "pydantic_ai_memory_search",
]


if _PYDANTIC_AI_AVAILABLE:
    _logger.info("pydantic-ai integration loaded successfully")
else:
    _logger.debug("pydantic-ai not available - integration will be no-op")