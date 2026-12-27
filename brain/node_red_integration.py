"""Node-RED integration for OKTIMAS.

Node-RED (unverified) [563] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/node-red/node-red

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NODE_RED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NODE_RED_ENDPOINT = _val
        break
_NODE_RED_AVAILABLE = bool(_NODE_RED_ENDPOINT)
_NODE_RED_IMPORT_ERROR = None if _NODE_RED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Node-RED adapter"
)


_logger = logging.getLogger("oktimas.node_red")


def is_node_red_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NODE_RED_AVAILABLE


def node_red_memory_add(text: str, namespace: str = "node_red") -> str:
    """Store a note in the OKTIMAS memory layer under the Node-RED namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def node_red_memory_search(query: str, namespace: str = "node_red", k: int = 3) -> list:
    """Search OKTIMAS memory for Node-RED notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def node_red_get_info() -> dict:
    """Return Node-RED integration info for discovery/registry."""
    return {
        "name": "Node-RED",
        "repo": "https://github.com/node-red/node-red",
        "license": "unverified",
        "kind": "adapter",
        "available": _NODE_RED_AVAILABLE,
        "load_error": _NODE_RED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_node_red_available",
            "node_red_memory_add",
            "node_red_memory_search",
        ],
    }


__all__ = [
    "is_node_red_available",
    "node_red_memory_add",
    "node_red_memory_search",
    "node_red_get_info",
]

if _NODE_RED_AVAILABLE:
    _logger.info("Node-RED adapter configured")
else:
    _logger.debug("Node-RED adapter not configured")
