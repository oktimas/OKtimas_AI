"""node-opcua integration for OKTIMAS.

node-opcua (unverified) [808] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/node-opcua/node-opcua

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NODE_OPCUA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NODE_OPCUA_ENDPOINT = _val
        break
_NODE_OPCUA_AVAILABLE = bool(_NODE_OPCUA_ENDPOINT)
_NODE_OPCUA_IMPORT_ERROR = None if _NODE_OPCUA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the node-opcua adapter"
)


_logger = logging.getLogger("oktimas.node_opcua")


def is_node_opcua_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NODE_OPCUA_AVAILABLE


def node_opcua_memory_add(text: str, namespace: str = "node_opcua") -> str:
    """Store a note in the OKTIMAS memory layer under the node-opcua namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def node_opcua_memory_search(query: str, namespace: str = "node_opcua", k: int = 3) -> list:
    """Search OKTIMAS memory for node-opcua notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def node_opcua_get_info() -> dict:
    """Return node-opcua integration info for discovery/registry."""
    return {
        "name": "node-opcua",
        "repo": "https://github.com/node-opcua/node-opcua",
        "license": "unverified",
        "kind": "adapter",
        "available": _NODE_OPCUA_AVAILABLE,
        "load_error": _NODE_OPCUA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_node_opcua_available",
            "node_opcua_memory_add",
            "node_opcua_memory_search",
        ],
    }


__all__ = [
    "is_node_opcua_available",
    "node_opcua_memory_add",
    "node_opcua_memory_search",
    "node_opcua_get_info",
]

if _NODE_OPCUA_AVAILABLE:
    _logger.info("node-opcua adapter configured")
else:
    _logger.debug("node-opcua adapter not configured")
