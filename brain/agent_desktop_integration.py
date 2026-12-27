"""agent-desktop integration for OKTIMAS.

agent-desktop (Apache-2.0) [14] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vercel-labs/agent-desktop

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_DESKTOP_URL',)
_AGENT_DESKTOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_DESKTOP_ENDPOINT = _val
        break
_AGENT_DESKTOP_AVAILABLE = bool(_AGENT_DESKTOP_ENDPOINT)
_AGENT_DESKTOP_IMPORT_ERROR = None if _AGENT_DESKTOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-desktop adapter"
)


_logger = logging.getLogger("oktimas.agent_desktop")


def is_agent_desktop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_DESKTOP_AVAILABLE


def agent_desktop_memory_add(text: str, namespace: str = "agent_desktop") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-desktop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_desktop_memory_search(query: str, namespace: str = "agent_desktop", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-desktop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_desktop_get_info() -> dict:
    """Return agent-desktop integration info for discovery/registry."""
    return {
        "name": "agent-desktop",
        "repo": "https://github.com/vercel-labs/agent-desktop",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENT_DESKTOP_AVAILABLE,
        "load_error": _AGENT_DESKTOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_desktop_available",
            "agent_desktop_memory_add",
            "agent_desktop_memory_search",
        ],
    }


__all__ = [
    "is_agent_desktop_available",
    "agent_desktop_memory_add",
    "agent_desktop_memory_search",
    "agent_desktop_get_info",
]

if _AGENT_DESKTOP_AVAILABLE:
    _logger.info("agent-desktop adapter configured")
else:
    _logger.debug("agent-desktop adapter not configured")
