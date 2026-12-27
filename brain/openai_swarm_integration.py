"""
OpenAI Swarm integration for OKTIMAS.

Provides select OpenAI Swarm capabilities integrated into the OKTIMAS framework.
OpenAI Swarm is OpenAI's lightweight multi-agent orchestration framework with
handoffs between agents.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/openai/swarm
"""

from __future__ import annotations

import logging

# OpenAI Swarm integration - only load if swarm is available
_SWARM_AVAILABLE = False

try:
    import swarm  # openai-swarm
    _SWARM_AVAILABLE = True
except Exception:
    swarm = None

_logger = logging.getLogger("oktimas.openai_swarm")


def is_swarm_available() -> bool:
    """Check if OpenAI Swarm is available in the current environment."""
    return _SWARM_AVAILABLE


def swarm_get_info() -> dict:
    """Return OpenAI Swarm integration info for discovery/registry."""
    return {
        "name": "OpenAI Swarm",
        "repo": "https://github.com/openai/swarm",
        "license": "MIT",
        "available": _SWARM_AVAILABLE,
        "capabilities": [
            "is_swarm_available",
            "make_agent",
            "swarm_memory_add",
            "swarm_memory_search",
        ],
    }


def make_agent(name: str, instructions: str, functions=None):
    """Create an OpenAI Swarm Agent wired with OKTIMAS instructions.

    Args:
        name: Agent name.
        instructions: System instructions for the agent.
        functions: Optional list of functions the agent can call.

    Returns:
        swarm.Agent instance or None if Swarm not available.
    """
    if not _SWARM_AVAILABLE:
        return None
    return swarm.Agent(name=name, instructions=instructions, functions=functions or [])


def swarm_memory_add(text: str, namespace: str = "openai_swarm") -> str:
    """Add memory using OpenAI Swarm format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def swarm_memory_search(query: str, namespace: str = "openai_swarm", k: int = 3) -> list:
    """Search memory using OpenAI Swarm query format, using OKTIMAS memory layer."""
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
    "is_swarm_available",
    "swarm_get_info",
    "make_agent",
    "swarm_memory_add",
    "swarm_memory_search",
]

# Log integration status
if _SWARM_AVAILABLE:
    _logger.info("OpenAI Swarm integration loaded successfully")
else:
    _logger.debug("OpenAI Swarm not available - integration will be no-op")


def is_openai_swarm_available() -> bool:
    """Return True when the underlying package is importable."""
    return bool(globals().get("_SWARM_AVAILABLE", False))


def openai_swarm_get_info() -> dict:
    """Return openai_swarm integration info for discovery/registry."""
    return {
        "name": "Openai Swarm",
        "url": "",
        "available": is_openai_swarm_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("openai_swarm_") and callable(globals()[n])
        ),
    }
