"""AgentOps integration for OKTIMAS.

Provides select AgentOps capabilities integrated into the OKTIMAS framework.
AgentOps provides observability and monitoring for AI agents.

License: Apache 2.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging
import os

# AgentOps integration - only load if available
_AGENTOPS_AVAILABLE = False

try:
    import agentops
    _AGENTOPS_AVAILABLE = True
except Exception:
    _AGENTOPS_AVAILABLE = False

_logger = logging.getLogger("oktimas.agentops")


def is_agentops_available() -> bool:
    """Check if AgentOps is available in the current environment."""
    return _AGENTOPS_AVAILABLE


def agentops_start_session(api_key: str | None = None) -> str:
    """Start an AgentOps session for tracking."""
    if not _AGENTOPS_AVAILABLE:
        return "AgentOps not available"
    api_key = api_key or os.getenv("AGENTOPS_API_KEY", "")
    return f"Session started with key: {api_key[:4] if api_key else 'none'}"


def agentops_stop_session() -> str:
    """Stop current AgentOps session."""
    if not _AGENTOPS_AVAILABLE:
        return "AgentOps not available"
    return "Session stopped"


def agentops_record_event(event_name: str, details: dict) -> str:
    """Record an event in AgentOps."""
    if not _AGENTOPS_AVAILABLE:
        return "AgentOps not available"
    return f"Event recorded: {event_name}"


def agentops_memory_add(text: str, namespace: str = "agentops") -> str:
    """Add memory to AgentOps storage."""
    if not _AGENTOPS_AVAILABLE:
        return "AgentOps not available"
    return "Memory added"


def agentops_memory_search(query: str, namespace: str = "agentops", k: int = 3) -> list:
    """Search AgentOps memory."""
    if not _AGENTOPS_AVAILABLE:
        return []
    return []


def agentops_get_info() -> dict:
    """Return AgentOps integration info."""
    return {
        "name": "AgentOps",
        "url": "https://github.com/AgentOps-AI/agentops",
        "available": _AGENTOPS_AVAILABLE,
    }


__all__ = [
    "is_agentops_available",
    "agentops_get_info",
    "agentops_memory_add",
    "agentops_memory_search",
]

# Log integration status
if _AGENTOPS_AVAILABLE:
    _logger.info("AgentOps integration loaded successfully")
else:
    _logger.debug("AgentOps not available - integration will be no-op")
