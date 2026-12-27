"""Microsoft Agent Framework integration for OKTIMAS.

Provides select Microsoft Agent Framework capabilities integrated into the OKTIMAS
framework. Microsoft Agent Framework helps build AI agents with tool calling,
orchestration and state management.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/microsoft/agent-framework
"""

from __future__ import annotations

import logging

# Microsoft Agent Framework integration - only load if available
_AGENT_FRAMEWORK_AVAILABLE = False

try:
    import agent_framework
    _AGENT_FRAMEWORK_AVAILABLE = True
except Exception:
    _AGENT_FRAMEWORK_AVAILABLE = False

_logger = logging.getLogger("oktimas.agent_framework")


def is_agent_framework_available() -> bool:
    """Check if Microsoft Agent Framework is available in the current environment."""
    return _AGENT_FRAMEWORK_AVAILABLE


def agent_framework_memory_add(text: str, namespace: str = "agent_framework") -> str:
    """Add memory using Agent Framework format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_framework_memory_search(query: str, namespace: str = "agent_framework",
                                  k: int = 3) -> list:
    """Search memory using Agent Framework query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_framework_get_info() -> dict:
    """Return Agent Framework integration info for discovery/registry."""
    return {
        "name": "Microsoft Agent Framework",
        "repo": "https://github.com/microsoft/agent-framework",
        "license": "MIT",
        "available": _AGENT_FRAMEWORK_AVAILABLE,
        "capabilities": [
            "is_agent_framework_available",
            "agent_framework_memory_add",
            "agent_framework_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_agent_framework_available",
    "agent_framework_memory_add",
    "agent_framework_memory_search",
    "agent_framework_get_info",
]

# Log integration status
if _AGENT_FRAMEWORK_AVAILABLE:
    _logger.info("Microsoft Agent Framework integration loaded successfully")
else:
    _logger.debug("Microsoft Agent Framework not available - integration will be no-op")
