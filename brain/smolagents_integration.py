"""smolagents integration for OKTIMAS.

Provides select smolagents capabilities integrated into the OKTIMAS framework.
smolagents is HuggingFace's framework for simple agent implementations.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/huggingface/smolagents
"""

from __future__ import annotations

import logging

# smolagents integration - only load if available
_SMOLAGENTS_AVAILABLE = False

try:
    import smolagents
    _SMOLAGENTS_AVAILABLE = True
except Exception:
    _SMOLAGENTS_AVAILABLE = False

_logger = logging.getLogger("oktimas.smolagents")


def is_smolagents_available() -> bool:
    """Check if smolagents is available in the current environment."""
    return _SMOLAGENTS_AVAILABLE


def create_agent(code_wrapper, **kwargs):
    """Create a smolagents agent integrated with OKTIMAS."""
    if not _SMOLAGENTS_AVAILABLE:
        return None

    try:
        from smolagents import CodeAgent, Tool

        if isinstance(code_wrapper, Tool):
            agent = CodeAgent(tools=[code_wrapper], **kwargs)
        else:
            agent = CodeAgent(**kwargs)

        return agent
    except Exception as e:
        _logger.error(f"Error creating smolagents agent: {e}")
        return None


def smolagents_memory_add(text: str, namespace: str = "smolagents") -> str:
    """Add memory using smolagents format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def smolagents_memory_search(query: str, namespace: str = "smolagents",
                             k: int = 3) -> list:
    """Search memory using smolagents query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def smolagents_get_info() -> dict:
    """Return smolagents integration info for discovery/registry."""
    return {
        "name": "smolagents",
        "repo": "https://github.com/huggingface/smolagents",
        "license": "MIT",
        "available": _SMOLAGENTS_AVAILABLE,
        "capabilities": [
            "is_smolagents_available",
            "create_agent",
            "smolagents_memory_add",
            "smolagents_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_smolagents_available",
    "create_agent",
    "smolagents_memory_add",
    "smolagents_memory_search",
    "smolagents_get_info",
]

# Log integration status
if _SMOLAGENTS_AVAILABLE:
    _logger.info("smolagents integration loaded successfully")
else:
    _logger.debug("smolagents not available - integration will be no-op")
