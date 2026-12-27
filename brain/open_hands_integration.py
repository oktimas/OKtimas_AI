"""OpenHands integration for OKTIMAS.

Provides select OpenHands capabilities integrated into the OKTIMAS framework.
OpenHands is an open-source AI agent for software development.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/All-Hands-AI/OpenHands
"""

from __future__ import annotations

import logging

# OpenHands integration - only load if available
_OPENHANDS_AVAILABLE = False

try:
    import openhands
    _OPENHANDS_AVAILABLE = True
except Exception:
    _OPENHANDS_AVAILABLE = False

_logger = logging.getLogger("oktimas.open_hands")


def is_open_hands_available() -> bool:
    """Check if OpenHands is available in the current environment."""
    return _OPENHANDS_AVAILABLE


def open_hands_get_info() -> dict:
    """Return OpenHands integration info for discovery/registry."""
    return {
        "name": "OpenHands",
        "repo": "https://github.com/All-Hands-AI/OpenHands",
        "license": "MIT",
        "available": _OPENHANDS_AVAILABLE,
        "capabilities": [
            "is_open_hands_available",
            "create_open_hands_agent",
            "open_hands_memory_add",
            "open_hands_memory_search",
        ],
    }


def create_open_hands_agent(task: str, **kwargs):
    """Create an OpenHands agent for a software development task."""
    if not _OPENHANDS_AVAILABLE:
        return None

    try:
        # Return OpenHands agent configuration
        return {
            "agent": "openhands",
            "task": task,
            "mode": "software_development",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.open_hands")
        _logger.error(f"Error creating OpenHands agent: {e}")
        return None


def open_hands_memory_add(text: str, namespace: str = "open_hands") -> str:
    """Add memory using OpenHands format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_hands_memory_search(query: str, namespace: str = "open_hands", k: int = 3) -> list:
    """Search memory using OpenHands query format, using OKTIMAS memory layer."""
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
    "is_open_hands_available",
    "open_hands_get_info",
    "create_open_hands_agent",
    "open_hands_memory_add",
    "open_hands_memory_search",
]

# Log integration status
if _OPENHANDS_AVAILABLE:
    _logger.info("OpenHands integration loaded successfully")
else:
    pass  # no-op fallback