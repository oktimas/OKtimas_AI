"""livekit-examples/agent-starter-node integration for OKTIMAS.

livekit-examples/agent-starter-node (unverified) [1079] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/livekit-examples/agent-starter-node

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AGENT_STARTER_NODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_STARTER_NODE_ENDPOINT = _val
        break
_AGENT_STARTER_NODE_AVAILABLE = bool(_AGENT_STARTER_NODE_ENDPOINT)
_AGENT_STARTER_NODE_IMPORT_ERROR = None if _AGENT_STARTER_NODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the livekit-examples/agent-starter-node adapter"
)


_logger = logging.getLogger("oktimas.agent_starter_node")


def is_agent_starter_node_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_STARTER_NODE_AVAILABLE


def agent_starter_node_memory_add(text: str, namespace: str = "agent_starter_node") -> str:
    """Store a note in the OKTIMAS memory layer under the livekit-examples/agent-starter-node namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_starter_node_memory_search(query: str, namespace: str = "agent_starter_node", k: int = 3) -> list:
    """Search OKTIMAS memory for livekit-examples/agent-starter-node notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_starter_node_get_info() -> dict:
    """Return livekit-examples/agent-starter-node integration info for discovery/registry."""
    return {
        "name": "livekit-examples/agent-starter-node",
        "repo": "https://github.com/livekit-examples/agent-starter-node",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_STARTER_NODE_AVAILABLE,
        "load_error": _AGENT_STARTER_NODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_starter_node_available",
            "agent_starter_node_memory_add",
            "agent_starter_node_memory_search",
        ],
    }


__all__ = [
    "is_agent_starter_node_available",
    "agent_starter_node_memory_add",
    "agent_starter_node_memory_search",
    "agent_starter_node_get_info",
]

if _AGENT_STARTER_NODE_AVAILABLE:
    _logger.info("livekit-examples/agent-starter-node adapter configured")
else:
    _logger.debug("livekit-examples/agent-starter-node adapter not configured")
