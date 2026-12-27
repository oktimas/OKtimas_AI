"""FinGPT integration for OKTIMAS.

Provides FinGPT capabilities integrated into the OKTIMAS framework.
Open-source financial LLMs

License: MIT (integrated as optional dependency)
Original: https://github.com/AI4Finance-Foundation/FinGPT
"""

from __future__ import annotations

import logging
import os

# FinGPT integration - only load if available
_FINGPT_AVAILABLE = False
_FINGPT_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_FINGPT_AVAILABLE = False
_FINGPT_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.fingpt")


def is_fingpt_available() -> bool:
    """Check if FinGPT is available in the current environment."""
    return _FINGPT_AVAILABLE


def fingpt_memory_add(text: str, namespace: str = "fingpt") -> str:
    """Add memory using FinGPT namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fingpt_memory_search(query: str, namespace: str = "fingpt", k: int = 3) -> list:
    """Search memory using FinGPT query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fingpt_get_info() -> dict:
    """Return FinGPT integration info for discovery/registry."""
    info = {
        "name": "FinGPT",
        "repo": "https://github.com/AI4Finance-Foundation/FinGPT",
        "license": "MIT",
        "available": _FINGPT_AVAILABLE,
        "load_error": _FINGPT_IMPORT_ERROR,
        "capabilities": [
            "is_fingpt_available",
            "fingpt_memory_add",
            "fingpt_memory_search",
        ],
    }

    return info


__all__ = [
    "is_fingpt_available",
    "fingpt_memory_add",
    "fingpt_memory_search",
    "fingpt_get_info",
]

if _FINGPT_AVAILABLE:
    _logger.info("FinGPT integration loaded successfully")
else:
    _logger.debug("FinGPT not available - integration will be no-op")
