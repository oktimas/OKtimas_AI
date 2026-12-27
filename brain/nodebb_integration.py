"""NodeBB integration for OKTIMAS.

NodeBB (unverified) [758] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NodeBB/NodeBB

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NODEBB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NODEBB_ENDPOINT = _val
        break
_NODEBB_AVAILABLE = bool(_NODEBB_ENDPOINT)
_NODEBB_IMPORT_ERROR = None if _NODEBB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NodeBB adapter"
)


_logger = logging.getLogger("oktimas.nodebb")


def is_nodebb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NODEBB_AVAILABLE


def nodebb_memory_add(text: str, namespace: str = "nodebb") -> str:
    """Store a note in the OKTIMAS memory layer under the NodeBB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nodebb_memory_search(query: str, namespace: str = "nodebb", k: int = 3) -> list:
    """Search OKTIMAS memory for NodeBB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nodebb_get_info() -> dict:
    """Return NodeBB integration info for discovery/registry."""
    return {
        "name": "NodeBB",
        "repo": "https://github.com/NodeBB/NodeBB",
        "license": "unverified",
        "kind": "adapter",
        "available": _NODEBB_AVAILABLE,
        "load_error": _NODEBB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nodebb_available",
            "nodebb_memory_add",
            "nodebb_memory_search",
        ],
    }


__all__ = [
    "is_nodebb_available",
    "nodebb_memory_add",
    "nodebb_memory_search",
    "nodebb_get_info",
]

if _NODEBB_AVAILABLE:
    _logger.info("NodeBB adapter configured")
else:
    _logger.debug("NodeBB adapter not configured")
