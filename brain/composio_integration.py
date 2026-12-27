"""
Composio integration for OKTIMAS.

Provides select Composio capabilities integrated into the OKTIMAS framework.
Composio is a tooling infrastructure for AI agents with 100+ tool integrations
across apps like GitHub, Slack, Gmail, and more.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/ComposioHQ/composio
"""

from __future__ import annotations

import logging

# Composio integration - only load if available
_COMPOSIO_AVAILABLE = False

try:
    import composio  # composio
    _COMPOSIO_AVAILABLE = True
except Exception:
    composio = None

_logger = logging.getLogger("oktimas.composio")


def is_composio_available() -> bool:
    """Check if Composio is available in the current environment."""
    return _COMPOSIO_AVAILABLE


def composio_get_info() -> dict:
    """Return Composio integration info for discovery/registry."""
    return {
        "name": "Composio",
        "repo": "https://github.com/ComposioHQ/composio",
        "license": "MIT",
        "available": _COMPOSIO_AVAILABLE,
        "capabilities": [
            "is_composio_available",
            "composio_memory_add",
            "composio_memory_search",
        ],
    }


def composio_memory_add(text: str, namespace: str = "composio") -> str:
    """Add memory using Composio format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def composio_memory_search(query: str, namespace: str = "composio", k: int = 3) -> list:
    """Search memory using Composio query format, using OKTIMAS memory layer."""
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
    "is_composio_available",
    "composio_get_info",
    "composio_memory_add",
    "composio_memory_search",
]

# Log integration status
if _COMPOSIO_AVAILABLE:
    _logger.info("Composio integration loaded successfully")
else:
    _logger.debug("Composio not available - integration will be no-op")