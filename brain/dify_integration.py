"""Dify integration for OKTIMAS.

Provides select Dify capabilities integrated into the OKTIMAS framework.
Dify is an LLM application development platform.

License: modified Apache-2.0 + commercial conditions; no upstream code copied
Original: https://github.com/langgenius/dify
"""

from __future__ import annotations

import logging

_DIFY_AVAILABLE = False

try:
    import dify
    _DIFY_AVAILABLE = True
except Exception:
    _DIFY_AVAILABLE = False

_logger = logging.getLogger("oktimas.dify")


def is_dify_available() -> bool:
    """Check if Dify is available in the current environment."""
    return _DIFY_AVAILABLE


def dify_get_info() -> dict:
    """Return Dify integration info for discovery/registry."""
    return {
        "name": "Dify",
        "repo": "https://github.com/langgenius/dify",
        "license": "modified Apache-2.0 + commercial conditions",
        "available": _DIFY_AVAILABLE,
        "capabilities": [
            "is_dify_available",
            "dify_memory_add",
            "dify_memory_search",
        ],
    }


def create_dify_workflow(workflow_name, **kwargs):
    """Not integrated; never fabricate a Dify workflow."""
    return None


def dify_memory_add(text: str, namespace: str = "dify") -> str:
    """Add memory using Dify format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dify_memory_search(query: str, namespace: str = "dify", k: int = 3) -> list:
    """Search memory using Dify query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_dify_available",
    "dify_get_info",
    "create_dify_workflow",
    "dify_memory_add",
    "dify_memory_search",
]

if _DIFY_AVAILABLE:
    _logger.info("Dify integration loaded successfully")
else:
    _logger.debug("Dify not available - integration will be no-op")
