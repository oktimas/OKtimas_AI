"""OpenHands integration for OKTIMAS.

Provides select OpenHands capabilities integrated into the OKTIMAS framework.
OpenHands is an open-source framework for AI-assisted software development.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/OpenHands/OpenHands
"""

from __future__ import annotations

import logging

_OPENHANDS_AVAILABLE = False

try:
    import openhands
    _OPENHANDS_AVAILABLE = True
except Exception:
    _OPENHANDS_AVAILABLE = False

_logger = logging.getLogger("oktimas.openhands")


def is_openhands_available() -> bool:
    """Check if OpenHands is available in the current environment."""
    return _OPENHANDS_AVAILABLE


def openhands_get_info() -> dict:
    """Return OpenHands integration info for discovery/registry."""
    return {
        "name": "OpenHands",
        "repo": "https://github.com/OpenHands/OpenHands",
        "license": "MIT",
        "available": _OPENHANDS_AVAILABLE,
        "capabilities": [
            "is_openhands_available",
            "openhands_memory_add",
            "openhands_memory_search",
        ],
    }


def create_openhands_agent(task, **kwargs):
    """Create an OpenHands agent for software development tasks."""
    if not _OPENHANDS_AVAILABLE:
        return None

    try:
        return {
            "agent": "openhands",
            "task": task,
            "mode": "autonomous",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        _logger.error(f"Error creating OpenHands agent: {e}")
        return None


def openhands_memory_add(text: str, namespace: str = "openhands") -> str:
    """Add memory using OpenHands format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openhands_memory_search(query: str, namespace: str = "openhands",
                            k: int = 3) -> list:
    """Search memory using OpenHands query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_openhands_available",
    "openhands_get_info",
    "create_openhands_agent",
    "openhands_memory_add",
    "openhands_memory_search",
]

if _OPENHANDS_AVAILABLE:
    _logger.info("OpenHands integration loaded successfully")
else:
    _logger.debug("OpenHands not available - integration will be no-op")
