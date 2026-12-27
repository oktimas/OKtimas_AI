"""gaianet-node integration for OKTIMAS.

gaianet-node (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gaianet-ai/gaianet-node

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GAIANET_NODE_URL',)
_GAIANET_NODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GAIANET_NODE_ENDPOINT = _val
        break
_GAIANET_NODE_AVAILABLE = bool(_GAIANET_NODE_ENDPOINT)
_GAIANET_NODE_IMPORT_ERROR = None if _GAIANET_NODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gaianet-node adapter"
)


_logger = logging.getLogger("oktimas.gaianet_node")


def is_gaianet_node_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GAIANET_NODE_AVAILABLE


def gaianet_node_memory_add(text: str, namespace: str = "gaianet_node") -> str:
    """Store a note in the OKTIMAS memory layer under the gaianet-node namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gaianet_node_memory_search(query: str, namespace: str = "gaianet_node", k: int = 3) -> list:
    """Search OKTIMAS memory for gaianet-node notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gaianet_node_get_info() -> dict:
    """Return gaianet-node integration info for discovery/registry."""
    return {
        "name": "gaianet-node",
        "repo": "https://github.com/gaianet-ai/gaianet-node",
        "license": "unverified",
        "kind": "adapter",
        "available": _GAIANET_NODE_AVAILABLE,
        "load_error": _GAIANET_NODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gaianet_node_available",
            "gaianet_node_memory_add",
            "gaianet_node_memory_search",
        ],
    }


__all__ = [
    "is_gaianet_node_available",
    "gaianet_node_memory_add",
    "gaianet_node_memory_search",
    "gaianet_node_get_info",
]

if _GAIANET_NODE_AVAILABLE:
    _logger.info("gaianet-node adapter configured")
else:
    _logger.debug("gaianet-node adapter not configured")
