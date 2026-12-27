"""AI Engineering Hub integration for OKTIMAS.

Provides AI Engineering Hub capabilities integrated into the OKTIMAS framework.
AI engineering tutorials and patterns

License: MIT (integrated as optional dependency)
Original: https://github.com/patchy631/ai-engineering-hub
"""

from __future__ import annotations

import logging
import os

# AI Engineering Hub integration - only load if available
_AI_ENGINEERING_HUB_AVAILABLE = False
_AI_ENGINEERING_HUB_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_AI_ENGINEERING_HUB_AVAILABLE = False
_AI_ENGINEERING_HUB_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.ai_engineering_hub")


def is_ai_engineering_hub_available() -> bool:
    """Check if AI Engineering Hub is available in the current environment."""
    return _AI_ENGINEERING_HUB_AVAILABLE


def ai_engineering_hub_memory_add(text: str, namespace: str = "ai_engineering_hub") -> str:
    """Add memory using AI Engineering Hub namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_engineering_hub_memory_search(query: str, namespace: str = "ai_engineering_hub", k: int = 3) -> list:
    """Search memory using AI Engineering Hub query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_engineering_hub_get_info() -> dict:
    """Return AI Engineering Hub integration info for discovery/registry."""
    info = {
        "name": "AI Engineering Hub",
        "repo": "https://github.com/patchy631/ai-engineering-hub",
        "license": "MIT",
        "available": _AI_ENGINEERING_HUB_AVAILABLE,
        "load_error": _AI_ENGINEERING_HUB_IMPORT_ERROR,
        "capabilities": [
            "is_ai_engineering_hub_available",
            "ai_engineering_hub_memory_add",
            "ai_engineering_hub_memory_search",
        ],
    }

    return info


__all__ = [
    "is_ai_engineering_hub_available",
    "ai_engineering_hub_memory_add",
    "ai_engineering_hub_memory_search",
    "ai_engineering_hub_get_info",
]

if _AI_ENGINEERING_HUB_AVAILABLE:
    _logger.info("AI Engineering Hub integration loaded successfully")
else:
    _logger.debug("AI Engineering Hub not available - integration will be no-op")
