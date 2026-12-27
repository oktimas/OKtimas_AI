"""agent-memory integration for OKTIMAS.

agent-memory (MIT) [90] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tigerless-labs/agent-memory

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_MEMORY_URL',)
_AGENT_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_MEMORY_ENDPOINT = _val
        break
_AGENT_MEMORY_AVAILABLE = bool(_AGENT_MEMORY_ENDPOINT)
_AGENT_MEMORY_IMPORT_ERROR = None if _AGENT_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-memory adapter"
)


_logger = logging.getLogger("oktimas.agent_memory")


def is_agent_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_MEMORY_AVAILABLE


def agent_memory_memory_add(text: str, namespace: str = "agent_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_memory_memory_search(query: str, namespace: str = "agent_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_memory_get_info() -> dict:
    """Return agent-memory integration info for discovery/registry."""
    return {
        "name": "agent-memory",
        "repo": "https://github.com/tigerless-labs/agent-memory",
        "license": "MIT",
        "kind": "adapter",
        "available": _AGENT_MEMORY_AVAILABLE,
        "load_error": _AGENT_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_memory_available",
            "agent_memory_memory_add",
            "agent_memory_memory_search",
        ],
    }


__all__ = [
    "is_agent_memory_available",
    "agent_memory_memory_add",
    "agent_memory_memory_search",
    "agent_memory_get_info",
]

if _AGENT_MEMORY_AVAILABLE:
    _logger.info("agent-memory adapter configured")
else:
    _logger.debug("agent-memory adapter not configured")
