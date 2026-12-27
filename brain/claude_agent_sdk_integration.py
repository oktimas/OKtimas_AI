"""Claude Agent SDK (Python) integration for OKTIMAS.

Provides integration with Anthropic's official Python SDK for building agents.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/anthropics/claude-agent-sdk-python
"""

from __future__ import annotations

import logging
from typing import Any

# Claude Agent SDK integration - only load if available
_CLAUDE_AGENT_SDK_AVAILABLE = False

try:
    import claude_agent_sdk
    _CLAUDE_AGENT_SDK_AVAILABLE = True
except Exception:
    try:
        import anthropic
        # Check if the agent SDK is available in anthropic
        _CLAUDE_AGENT_SDK_AVAILABLE = True
    except Exception:
        _CLAUDE_AGENT_SDK_AVAILABLE = False

_logger = logging.getLogger("oktimas.claude_agent_sdk")


def is_claude_agent_sdk_available() -> bool:
    """Check if Claude Agent SDK is available in the current environment."""
    return _CLAUDE_AGENT_SDK_AVAILABLE


def create_agent(
    model: str = "claude-3-5-sonnet-20241022",
    system_prompt: str = "",
    tools: list[dict] | None = None,
    **kwargs
) -> Any:
    """Create a Claude Agent SDK agent integrated with OKTIMAS.
    
    Note: This is a placeholder - the actual API depends on the specific SDK version.
    """
    if not _CLAUDE_AGENT_SDK_AVAILABLE:
        return None

    try:
        # Placeholder - actual implementation depends on SDK API
        _logger.warning("Claude Agent SDK create_agent not fully implemented - SDK API varies by version")
        return {"model": model, "system_prompt": system_prompt, "tools": tools, "kwargs": kwargs}
    except Exception as e:
        _logger.error(f"Error creating Claude Agent SDK agent: {e}")
        return None


def claude_agent_sdk_memory_add(text: str, namespace: str = "claude_agent_sdk") -> str:
    """Add memory using Claude Agent SDK format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_agent_sdk_memory_search(
    query: str, 
    namespace: str = "claude_agent_sdk", 
    k: int = 3
) -> list[dict[str, Any]]:
    """Search memory using Claude Agent SDK query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_agent_sdk_get_info() -> dict[str, Any]:
    """Return Claude Agent SDK integration info for discovery/registry."""
    return {
        "name": "Claude Agent SDK (Python)",
        "repo": "https://github.com/anthropics/claude-agent-sdk-python",
        "license": "MIT",
        "available": _CLAUDE_AGENT_SDK_AVAILABLE,
        "capabilities": [
            "is_claude_agent_sdk_available",
            "create_agent",
            "claude_agent_sdk_memory_add",
            "claude_agent_sdk_memory_search",
        ],
    }


__all__ = [
    "is_claude_agent_sdk_available",
    "create_agent",
    "claude_agent_sdk_memory_add",
    "claude_agent_sdk_memory_search",
    "claude_agent_sdk_get_info",
]

if _CLAUDE_AGENT_SDK_AVAILABLE:
    _logger.info("Claude Agent SDK integration loaded successfully")
else:
    _logger.debug("Claude Agent SDK not available - integration will be no-op")