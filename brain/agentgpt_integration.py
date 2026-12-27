"""
AgentGPT integration for OKTIMAS.

Provides select AgentGPT capabilities integrated into the OKTIMAS framework.
AgentGPT is a platform for configuring and deploying autonomous AI agents
with goal-based task execution and web UI.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/reworkd/AgentGPT
"""

from __future__ import annotations

import logging

# AgentGPT integration - only load if available
_AGENTGPT_AVAILABLE = False

try:
    import agentgpt  # agentgpt
    _AGENTGPT_AVAILABLE = True
except Exception:
    agentgpt = None

_logger = logging.getLogger("oktimas.agentgpt")


def is_agentgpt_available() -> bool:
    """Check if AgentGPT is available in the current environment."""
    return _AGENTGPT_AVAILABLE


def agentgpt_get_info() -> dict:
    """Return AgentGPT integration info for discovery/registry."""
    return {
        "name": "AgentGPT",
        "repo": "https://github.com/reworkd/AgentGPT",
        "license": "MIT",
        "available": _AGENTGPT_AVAILABLE,
        "capabilities": [
            "is_agentgpt_available",
            "agentgpt_memory_add",
            "agentgpt_memory_search",
        ],
    }


def agentgpt_memory_add(text: str, namespace: str = "agentgpt") -> str:
    """Add memory using AgentGPT format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentgpt_memory_search(query: str, namespace: str = "agentgpt", k: int = 3) -> list:
    """Search memory using AgentGPT query format, using OKTIMAS memory layer."""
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
    "is_agentgpt_available",
    "agentgpt_get_info",
    "agentgpt_memory_add",
    "agentgpt_memory_search",
]

# Log integration status
if _AGENTGPT_AVAILABLE:
    _logger.info("AgentGPT integration loaded successfully")
else:
    _logger.debug("AgentGPT not available - integration will be no-op")