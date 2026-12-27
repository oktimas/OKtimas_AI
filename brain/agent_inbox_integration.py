"""agent-inbox integration for OKTIMAS.

agent-inbox (unverified) [1438] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/agent-inbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AGENT_INBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_INBOX_ENDPOINT = _val
        break
_AGENT_INBOX_AVAILABLE = bool(_AGENT_INBOX_ENDPOINT)
_AGENT_INBOX_IMPORT_ERROR = None if _AGENT_INBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-inbox adapter"
)


_logger = logging.getLogger("oktimas.agent_inbox")


def is_agent_inbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_INBOX_AVAILABLE


def agent_inbox_memory_add(text: str, namespace: str = "agent_inbox") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-inbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_inbox_memory_search(query: str, namespace: str = "agent_inbox", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-inbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_inbox_get_info() -> dict:
    """Return agent-inbox integration info for discovery/registry."""
    return {
        "name": "agent-inbox",
        "repo": "https://github.com/langchain-ai/agent-inbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_INBOX_AVAILABLE,
        "load_error": _AGENT_INBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_inbox_available",
            "agent_inbox_memory_add",
            "agent_inbox_memory_search",
        ],
    }


__all__ = [
    "is_agent_inbox_available",
    "agent_inbox_memory_add",
    "agent_inbox_memory_search",
    "agent_inbox_get_info",
]

if _AGENT_INBOX_AVAILABLE:
    _logger.info("agent-inbox adapter configured")
else:
    _logger.debug("agent-inbox adapter not configured")
