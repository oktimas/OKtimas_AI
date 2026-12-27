"""
DSPy integration for OKTIMAS.

Provides select DSPy capabilities integrated into the OKTIMAS framework.
DSPy is Stanford's framework for programming language models with declarative
prompts and optimization.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/stanfordnlp/dspy
"""

from __future__ import annotations

import logging

# DSPy integration - only load if available
_DSPY_AVAILABLE = False

try:
    import dspy  # dspy
    _DSPY_AVAILABLE = True
except Exception:
    dspy = None

_logger = logging.getLogger("oktimas.dspy")


def is_dspy_available() -> bool:
    """Check if DSPy is available in the current environment."""
    return _DSPY_AVAILABLE


def dspy_get_info() -> dict:
    """Return DSPy integration info for discovery/registry."""
    return {
        "name": "DSPy",
        "repo": "https://github.com/stanfordnlp/dspy",
        "license": "MIT",
        "available": _DSPY_AVAILABLE,
        "capabilities": [
            "is_dspy_available",
            "dspy_memory_add",
            "dspy_memory_search",
        ],
    }


def dspy_memory_add(text: str, namespace: str = "dspy") -> str:
    """Add memory using DSPy format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dspy_memory_search(query: str, namespace: str = "dspy", k: int = 3) -> list:
    """Search memory using DSPy query format, using OKTIMAS memory layer."""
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
    "is_dspy_available",
    "dspy_get_info",
    "dspy_memory_add",
    "dspy_memory_search",
]

# Log integration status
if _DSPY_AVAILABLE:
    _logger.info("DSPy integration loaded successfully")
else:
    _logger.debug("DSPy not available - integration will be no-op")