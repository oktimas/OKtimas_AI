"""NodeBB/NodeBB integration for OKTIMAS.

NodeBB/NodeBB (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nodebb/nodebb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NODEBB_NODEBB_URL',)
_NODEBB_NODEBB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NODEBB_NODEBB_ENDPOINT = _val
        break
_NODEBB_NODEBB_AVAILABLE = bool(_NODEBB_NODEBB_ENDPOINT)
_NODEBB_NODEBB_IMPORT_ERROR = None if _NODEBB_NODEBB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NodeBB/NodeBB adapter"
)


_logger = logging.getLogger("oktimas.nodebb_nodebb")


def is_nodebb_nodebb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NODEBB_NODEBB_AVAILABLE


def nodebb_nodebb_memory_add(text: str, namespace: str = "nodebb_nodebb") -> str:
    """Store a note in the OKTIMAS memory layer under the NodeBB/NodeBB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nodebb_nodebb_memory_search(query: str, namespace: str = "nodebb_nodebb", k: int = 3) -> list:
    """Search OKTIMAS memory for NodeBB/NodeBB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nodebb_nodebb_get_info() -> dict:
    """Return NodeBB/NodeBB integration info for discovery/registry."""
    return {
        "name": "NodeBB/NodeBB",
        "repo": "https://github.com/nodebb/nodebb",
        "license": "unverified",
        "kind": "adapter",
        "available": _NODEBB_NODEBB_AVAILABLE,
        "load_error": _NODEBB_NODEBB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nodebb_nodebb_available",
            "nodebb_nodebb_memory_add",
            "nodebb_nodebb_memory_search",
        ],
    }


__all__ = [
    "is_nodebb_nodebb_available",
    "nodebb_nodebb_memory_add",
    "nodebb_nodebb_memory_search",
    "nodebb_nodebb_get_info",
]

if _NODEBB_NODEBB_AVAILABLE:
    _logger.info("NodeBB/NodeBB adapter configured")
else:
    _logger.debug("NodeBB/NodeBB adapter not configured")
