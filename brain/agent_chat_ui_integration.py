"""Agent Chat UI integration for OKTIMAS.

Agent Chat UI (unverified) [329] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/agent-chat-ui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_CHAT_UI_URL',)
_AGENT_CHAT_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_CHAT_UI_ENDPOINT = _val
        break
_AGENT_CHAT_UI_AVAILABLE = bool(_AGENT_CHAT_UI_ENDPOINT)
_AGENT_CHAT_UI_IMPORT_ERROR = None if _AGENT_CHAT_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent Chat UI adapter"
)


_logger = logging.getLogger("oktimas.agent_chat_ui")


def is_agent_chat_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_CHAT_UI_AVAILABLE


def agent_chat_ui_memory_add(text: str, namespace: str = "agent_chat_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent Chat UI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_chat_ui_memory_search(query: str, namespace: str = "agent_chat_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent Chat UI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_chat_ui_get_info() -> dict:
    """Return Agent Chat UI integration info for discovery/registry."""
    return {
        "name": "Agent Chat UI",
        "repo": "https://github.com/langchain-ai/agent-chat-ui",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_CHAT_UI_AVAILABLE,
        "load_error": _AGENT_CHAT_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_chat_ui_available",
            "agent_chat_ui_memory_add",
            "agent_chat_ui_memory_search",
        ],
    }


__all__ = [
    "is_agent_chat_ui_available",
    "agent_chat_ui_memory_add",
    "agent_chat_ui_memory_search",
    "agent_chat_ui_get_info",
]

if _AGENT_CHAT_UI_AVAILABLE:
    _logger.info("Agent Chat UI adapter configured")
else:
    _logger.debug("Agent Chat UI adapter not configured")
