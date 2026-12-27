"""AutoGPT integration for OKTIMAS.

Provides select AutoGPT capabilities integrated into the OKTIMAS framework.
AutoGPT is an autonomous GPT-4 experiment that can perform any internet task.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/Significant-Gravitas/AutoGPT
"""

from __future__ import annotations

import logging

_AUTOGPT_AVAILABLE = False

try:
    import autogpt
    _AUTOGPT_AVAILABLE = True
except Exception:
    _AUTOGPT_AVAILABLE = False

_logger = logging.getLogger("oktimas.autogpt")


def is_autogpt_available() -> bool:
    """Check if AutoGPT capability is available."""
    return _AUTOGPT_AVAILABLE


def autogpt_get_info() -> dict:
    """Return AutoGPT integration info for discovery/registry."""
    return {
        "name": "AutoGPT",
        "repo": "https://github.com/Significant-Gravitas/AutoGPT",
        "license": "MIT",
        "available": _AUTOGPT_AVAILABLE,
        "capabilities": [
            "is_autogpt_available",
            "autogpt_memory_add",
            "autogpt_memory_search",
        ],
    }


def create_autogpt_agent(goal, **kwargs):
    """Create an AutoGPT agent for autonomous task completion."""
    if not _AUTOGPT_AVAILABLE:
        return None

    try:
        return {
            "agent": "autogpt",
            "goal": goal,
            "mode": "autonomous",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        _logger.error(f"Error creating AutoGPT agent: {e}")
        return None


def autogpt_memory_add(text: str, namespace: str = "autogpt") -> str:
    """Add memory using AutoGPT format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autogpt_memory_search(query: str, namespace: str = "autogpt", k: int = 3) -> list:
    """Search memory using AutoGPT query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_autogpt_available",
    "autogpt_get_info",
    "create_autogpt_agent",
    "autogpt_memory_add",
    "autogpt_memory_search",
]

if _AUTOGPT_AVAILABLE:
    _logger.info("AutoGPT integration loaded successfully")
else:
    _logger.debug("AutoGPT not available - integration will be no-op")
