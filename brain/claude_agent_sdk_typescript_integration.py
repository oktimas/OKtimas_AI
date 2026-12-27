"""anthropics/claude-agent-sdk-typescript integration for OKTIMAS.

anthropics/claude-agent-sdk-typescript (unverified) [1129] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/claude-agent-sdk-typescript

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CLAUDE_AGENT_SDK_TYPESCRIPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_AGENT_SDK_TYPESCRIPT_ENDPOINT = _val
        break
_CLAUDE_AGENT_SDK_TYPESCRIPT_AVAILABLE = bool(_CLAUDE_AGENT_SDK_TYPESCRIPT_ENDPOINT)
_CLAUDE_AGENT_SDK_TYPESCRIPT_IMPORT_ERROR = None if _CLAUDE_AGENT_SDK_TYPESCRIPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anthropics/claude-agent-sdk-typescript adapter"
)


_logger = logging.getLogger("oktimas.claude_agent_sdk_typescript")


def is_claude_agent_sdk_typescript_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_AGENT_SDK_TYPESCRIPT_AVAILABLE


def claude_agent_sdk_typescript_memory_add(text: str, namespace: str = "claude_agent_sdk_typescript") -> str:
    """Store a note in the OKTIMAS memory layer under the anthropics/claude-agent-sdk-typescript namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_agent_sdk_typescript_memory_search(query: str, namespace: str = "claude_agent_sdk_typescript", k: int = 3) -> list:
    """Search OKTIMAS memory for anthropics/claude-agent-sdk-typescript notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_agent_sdk_typescript_get_info() -> dict:
    """Return anthropics/claude-agent-sdk-typescript integration info for discovery/registry."""
    return {
        "name": "anthropics/claude-agent-sdk-typescript",
        "repo": "https://github.com/anthropics/claude-agent-sdk-typescript",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_AGENT_SDK_TYPESCRIPT_AVAILABLE,
        "load_error": _CLAUDE_AGENT_SDK_TYPESCRIPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_agent_sdk_typescript_available",
            "claude_agent_sdk_typescript_memory_add",
            "claude_agent_sdk_typescript_memory_search",
        ],
    }


__all__ = [
    "is_claude_agent_sdk_typescript_available",
    "claude_agent_sdk_typescript_memory_add",
    "claude_agent_sdk_typescript_memory_search",
    "claude_agent_sdk_typescript_get_info",
]

if _CLAUDE_AGENT_SDK_TYPESCRIPT_AVAILABLE:
    _logger.info("anthropics/claude-agent-sdk-typescript adapter configured")
else:
    _logger.debug("anthropics/claude-agent-sdk-typescript adapter not configured")
