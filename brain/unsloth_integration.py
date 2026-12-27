"""Unsloth integration for OKTIMAS.

Provides Unsloth capabilities integrated into the OKTIMAS framework.
Fast LLM fine-tuning

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/unslothai/unsloth
"""

from __future__ import annotations

import logging
import os

# Unsloth integration - only load if available
_UNSLOTH_AVAILABLE = False
_UNSLOTH_IMPORT_ERROR = None
try:
    import unsloth
    _UNSLOTH_AVAILABLE = True
    _UNSLOTH_IMPORT_ERROR = None
except Exception as exc:
    _UNSLOTH_AVAILABLE = False
    _UNSLOTH_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.unsloth")


def is_unsloth_available() -> bool:
    """Check if Unsloth is available in the current environment."""
    return _UNSLOTH_AVAILABLE


def unsloth_memory_add(text: str, namespace: str = "unsloth") -> str:
    """Add memory using Unsloth namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unsloth_memory_search(query: str, namespace: str = "unsloth", k: int = 3) -> list:
    """Search memory using Unsloth query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unsloth_get_info() -> dict:
    """Return Unsloth integration info for discovery/registry."""
    info = {
        "name": "Unsloth",
        "repo": "https://github.com/unslothai/unsloth",
        "license": "Apache-2.0",
        "available": _UNSLOTH_AVAILABLE,
        "load_error": _UNSLOTH_IMPORT_ERROR,
        "capabilities": [
            "is_unsloth_available",
            "unsloth_memory_add",
            "unsloth_memory_search",
        ],
    }

    return info


__all__ = [
    "is_unsloth_available",
    "unsloth_memory_add",
    "unsloth_memory_search",
    "unsloth_get_info",
]

if _UNSLOTH_AVAILABLE:
    _logger.info("Unsloth integration loaded successfully")
else:
    _logger.debug("Unsloth not available - integration will be no-op")
