"""Axolotl integration for OKTIMAS.

Provides Axolotl capabilities integrated into the OKTIMAS framework.
LLM fine-tuning tool

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/axolotl-ai-cloud/axolotl
"""

from __future__ import annotations

import logging
import os

# Axolotl integration - only load if available
_AXOLOTL_AVAILABLE = False
_AXOLOTL_IMPORT_ERROR = None
try:
    import axolotl
    _AXOLOTL_AVAILABLE = True
    _AXOLOTL_IMPORT_ERROR = None
except Exception as exc:
    _AXOLOTL_AVAILABLE = False
    _AXOLOTL_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.axolotl")


def is_axolotl_available() -> bool:
    """Check if Axolotl is available in the current environment."""
    return _AXOLOTL_AVAILABLE


def axolotl_memory_add(text: str, namespace: str = "axolotl") -> str:
    """Add memory using Axolotl namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def axolotl_memory_search(query: str, namespace: str = "axolotl", k: int = 3) -> list:
    """Search memory using Axolotl query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def axolotl_get_info() -> dict:
    """Return Axolotl integration info for discovery/registry."""
    info = {
        "name": "Axolotl",
        "repo": "https://github.com/axolotl-ai-cloud/axolotl",
        "license": "Apache-2.0",
        "available": _AXOLOTL_AVAILABLE,
        "load_error": _AXOLOTL_IMPORT_ERROR,
        "capabilities": [
            "is_axolotl_available",
            "axolotl_memory_add",
            "axolotl_memory_search",
        ],
    }

    return info


__all__ = [
    "is_axolotl_available",
    "axolotl_memory_add",
    "axolotl_memory_search",
    "axolotl_get_info",
]

if _AXOLOTL_AVAILABLE:
    _logger.info("Axolotl integration loaded successfully")
else:
    _logger.debug("Axolotl not available - integration will be no-op")
