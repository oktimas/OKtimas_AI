"""anthropics/claude-agent-sdk-demos integration for OKTIMAS.

anthropics/claude-agent-sdk-demos (unverified) [1130] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/claude-agent-sdk-demos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CLAUDE_AGENT_SDK_DEMOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_AGENT_SDK_DEMOS_ENDPOINT = _val
        break
_CLAUDE_AGENT_SDK_DEMOS_AVAILABLE = bool(_CLAUDE_AGENT_SDK_DEMOS_ENDPOINT)
_CLAUDE_AGENT_SDK_DEMOS_IMPORT_ERROR = None if _CLAUDE_AGENT_SDK_DEMOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anthropics/claude-agent-sdk-demos adapter"
)


_logger = logging.getLogger("oktimas.claude_agent_sdk_demos")


def is_claude_agent_sdk_demos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_AGENT_SDK_DEMOS_AVAILABLE


def claude_agent_sdk_demos_memory_add(text: str, namespace: str = "claude_agent_sdk_demos") -> str:
    """Store a note in the OKTIMAS memory layer under the anthropics/claude-agent-sdk-demos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_agent_sdk_demos_memory_search(query: str, namespace: str = "claude_agent_sdk_demos", k: int = 3) -> list:
    """Search OKTIMAS memory for anthropics/claude-agent-sdk-demos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_agent_sdk_demos_get_info() -> dict:
    """Return anthropics/claude-agent-sdk-demos integration info for discovery/registry."""
    return {
        "name": "anthropics/claude-agent-sdk-demos",
        "repo": "https://github.com/anthropics/claude-agent-sdk-demos",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_AGENT_SDK_DEMOS_AVAILABLE,
        "load_error": _CLAUDE_AGENT_SDK_DEMOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_agent_sdk_demos_available",
            "claude_agent_sdk_demos_memory_add",
            "claude_agent_sdk_demos_memory_search",
        ],
    }


__all__ = [
    "is_claude_agent_sdk_demos_available",
    "claude_agent_sdk_demos_memory_add",
    "claude_agent_sdk_demos_memory_search",
    "claude_agent_sdk_demos_get_info",
]

if _CLAUDE_AGENT_SDK_DEMOS_AVAILABLE:
    _logger.info("anthropics/claude-agent-sdk-demos adapter configured")
else:
    _logger.debug("anthropics/claude-agent-sdk-demos adapter not configured")
