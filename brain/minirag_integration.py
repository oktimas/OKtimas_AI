"""MiniRAG integration for OKTIMAS.

MiniRAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hkuds/minirag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINIRAG_URL',)
_MINIRAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINIRAG_ENDPOINT = _val
        break
_MINIRAG_AVAILABLE = bool(_MINIRAG_ENDPOINT)
_MINIRAG_IMPORT_ERROR = None if _MINIRAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MiniRAG adapter"
)


_logger = logging.getLogger("oktimas.minirag")


def is_minirag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINIRAG_AVAILABLE


def minirag_memory_add(text: str, namespace: str = "minirag") -> str:
    """Store a note in the OKTIMAS memory layer under the MiniRAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def minirag_memory_search(query: str, namespace: str = "minirag", k: int = 3) -> list:
    """Search OKTIMAS memory for MiniRAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def minirag_get_info() -> dict:
    """Return MiniRAG integration info for discovery/registry."""
    return {
        "name": "MiniRAG",
        "repo": "https://github.com/hkuds/minirag",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINIRAG_AVAILABLE,
        "load_error": _MINIRAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_minirag_available",
            "minirag_memory_add",
            "minirag_memory_search",
        ],
    }


__all__ = [
    "is_minirag_available",
    "minirag_memory_add",
    "minirag_memory_search",
    "minirag_get_info",
]

if _MINIRAG_AVAILABLE:
    _logger.info("MiniRAG adapter configured")
else:
    _logger.debug("MiniRAG adapter not configured")
