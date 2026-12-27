"""Node.js integration for OKTIMAS.

Node.js (unverified) [489] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nodejs/node

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NODE_ENDPOINT = _val
        break
_NODE_AVAILABLE = bool(_NODE_ENDPOINT)
_NODE_IMPORT_ERROR = None if _NODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Node.js adapter"
)


_logger = logging.getLogger("oktimas.node")


def is_node_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NODE_AVAILABLE


def node_memory_add(text: str, namespace: str = "node") -> str:
    """Store a note in the OKTIMAS memory layer under the Node.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def node_memory_search(query: str, namespace: str = "node", k: int = 3) -> list:
    """Search OKTIMAS memory for Node.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def node_get_info() -> dict:
    """Return Node.js integration info for discovery/registry."""
    return {
        "name": "Node.js",
        "repo": "https://github.com/nodejs/node",
        "license": "unverified",
        "kind": "adapter",
        "available": _NODE_AVAILABLE,
        "load_error": _NODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_node_available",
            "node_memory_add",
            "node_memory_search",
        ],
    }


__all__ = [
    "is_node_available",
    "node_memory_add",
    "node_memory_search",
    "node_get_info",
]

if _NODE_AVAILABLE:
    _logger.info("Node.js adapter configured")
else:
    _logger.debug("Node.js adapter not configured")
