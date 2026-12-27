"""Memgraph integration for OKTIMAS.

Memgraph (BSL-1.1) [B262] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/memgraph/memgraph

License: BSL-1.1. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMGRAPH_URL',)
_MEMGRAPH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMGRAPH_ENDPOINT = _val
        break
_MEMGRAPH_AVAILABLE = bool(_MEMGRAPH_ENDPOINT)
_MEMGRAPH_IMPORT_ERROR = None if _MEMGRAPH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Memgraph adapter"
)


_logger = logging.getLogger("oktimas.memgraph")


def is_memgraph_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMGRAPH_AVAILABLE


def memgraph_memory_add(text: str, namespace: str = "memgraph") -> str:
    """Store a note in the OKTIMAS memory layer under the Memgraph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memgraph_memory_search(query: str, namespace: str = "memgraph", k: int = 3) -> list:
    """Search OKTIMAS memory for Memgraph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memgraph_get_info() -> dict:
    """Return Memgraph integration info for discovery/registry."""
    return {
        "name": "Memgraph",
        "repo": "https://github.com/memgraph/memgraph",
        "license": "BSL-1.1",
        "kind": "adapter",
        "available": _MEMGRAPH_AVAILABLE,
        "load_error": _MEMGRAPH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memgraph_available",
            "memgraph_memory_add",
            "memgraph_memory_search",
        ],
    }


__all__ = [
    "is_memgraph_available",
    "memgraph_memory_add",
    "memgraph_memory_search",
    "memgraph_get_info",
]

if _MEMGRAPH_AVAILABLE:
    _logger.info("Memgraph adapter configured")
else:
    _logger.debug("Memgraph adapter not configured")
