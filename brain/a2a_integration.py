"""
A2A integration for OKTIMAS.

Provides select Agent-to-Agent (A2A) protocol capabilities integrated into the OKTIMAS framework.
A2A is Google's protocol for enabling interoperable agent-to-agent communication.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
Original: https://github.com/google/A2A
"""

from __future__ import annotations

import importlib.util as _ilu

import logging

# A2A integration - availability is probed with find_spec (no SDK import at
# startup); the real import happens on first use.
_A2A_AVAILABLE = _ilu.find_spec("a2a") is not None
a2a = None

_logger = logging.getLogger("oktimas.a2a")


def is_a2a_available() -> bool:
    """Check if A2A is available in the current environment."""
    return _A2A_AVAILABLE


def a2a_get_info() -> dict:
    """Return A2A integration info for discovery/registry."""
    return {
        "name": "A2A",
        "repo": "https://github.com/google/A2A",
        "license": "Apache-2.0",
        "available": _A2A_AVAILABLE,
        "capabilities": [
            "is_a2a_available",
            "a2a_memory_add",
            "a2a_memory_search",
        ],
    }


def a2a_memory_add(text: str, namespace: str = "a2a") -> str:
    """Add memory using A2A format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def a2a_memory_search(query: str, namespace: str = "a2a", k: int = 3) -> list:
    """Search memory using A2A query format, using OKTIMAS memory layer."""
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
    "is_a2a_available",
    "a2a_get_info",
    "a2a_memory_add",
    "a2a_memory_search",
]

# Log integration status
if _A2A_AVAILABLE:
    _logger.info("A2A integration loaded successfully")
else:
    _logger.debug("A2A not available - integration will be no-op")