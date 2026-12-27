"""Agent-Reach integration for OKTIMAS.

Agent-Reach (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/panniantong/agent-reach

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_REACH_URL',)
_AGENT_REACH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_REACH_ENDPOINT = _val
        break
_AGENT_REACH_AVAILABLE = bool(_AGENT_REACH_ENDPOINT)
_AGENT_REACH_IMPORT_ERROR = None if _AGENT_REACH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent-Reach adapter"
)


_logger = logging.getLogger("oktimas.agent_reach")


def is_agent_reach_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_REACH_AVAILABLE


def agent_reach_memory_add(text: str, namespace: str = "agent_reach") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent-Reach namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_reach_memory_search(query: str, namespace: str = "agent_reach", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent-Reach notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_reach_get_info() -> dict:
    """Return Agent-Reach integration info for discovery/registry."""
    return {
        "name": "Agent-Reach",
        "repo": "https://github.com/panniantong/agent-reach",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_REACH_AVAILABLE,
        "load_error": _AGENT_REACH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_reach_available",
            "agent_reach_memory_add",
            "agent_reach_memory_search",
        ],
    }


__all__ = [
    "is_agent_reach_available",
    "agent_reach_memory_add",
    "agent_reach_memory_search",
    "agent_reach_get_info",
]

if _AGENT_REACH_AVAILABLE:
    _logger.info("Agent-Reach adapter configured")
else:
    _logger.debug("Agent-Reach adapter not configured")
