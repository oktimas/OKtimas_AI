"""AgentZero integration for OKTIMAS.

Provides select AgentZero capabilities integrated into the OKTIMAS framework.
AgentZero is a personal, organic AI agent framework.

License: Apache 2.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# AgentZero integration - check via package
_AGENT_ZERO_AVAILABLE = False

try:
    import agent_zero  # noqa
    _AGENT_ZERO_AVAILABLE = True
except Exception:
    _AGENT_ZERO_AVAILABLE = False

_logger = logging.getLogger("oktimas.agent_zero")


def is_agent_zero_available() -> bool:
    """Check if AgentZero is available in the current environment."""
    return _AGENT_ZERO_AVAILABLE


def create_agent_zero_agent(model="gpt-4o-mini", **kwargs) -> dict:
    """Create an AgentZero agent (config shim)."""
    if not _AGENT_ZERO_AVAILABLE:
        return {"status": "error", "message": "AgentZero not available"}
    return {"status": "success", "agent": {"model": model, **kwargs}}


def agent_zero_memory_add(text: str, namespace: str = "agent_zero") -> str:
    """Add memory to AgentZero storage."""
    try:
        from brain.memory_layer import memory_add
        return memory_add(text, namespace)
    except Exception:
        return "Memory layer unavailable"


def agent_zero_memory_search(query: str, namespace: str = "agent_zero", k: int = 3) -> list:
    """Search AgentZero memory."""
    try:
        from brain.memory_layer import memory_search
        return memory_search(query, namespace, k)
    except Exception:
        return []


def agent_zero_get_info() -> dict:
    """Return AgentZero integration info."""
    return {
        "name": "AgentZero",
        "url": "https://github.com/agent0ai/agent-zero",
        "license": "Apache-2.0",
        "available": _AGENT_ZERO_AVAILABLE,
        "functions": [
            "is_agent_zero_available",
            "create_agent_zero_agent",
            "agent_zero_memory_add",
            "agent_zero_memory_search",
            "agent_zero_get_info",
        ],
    }


__all__ = [
    "is_agent_zero_available",
    "create_agent_zero_agent",
    "agent_zero_memory_add",
    "agent_zero_memory_search",
    "agent_zero_get_info",
]

if _AGENT_ZERO_AVAILABLE:
    _logger.info("AgentZero integration loaded successfully")
else:
    _logger.debug("AgentZero not available - integration will be no-op")
