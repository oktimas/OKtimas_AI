"""IronRAG integration for OKTIMAS.

IronRAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mlimarenko/IronRAG

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IRONRAG_URL',)
_IRONRAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IRONRAG_ENDPOINT = _val
        break
_IRONRAG_AVAILABLE = bool(_IRONRAG_ENDPOINT)
_IRONRAG_IMPORT_ERROR = None if _IRONRAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the IronRAG adapter"
)


_logger = logging.getLogger("oktimas.ironrag")


def is_ironrag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IRONRAG_AVAILABLE


def ironrag_memory_add(text: str, namespace: str = "ironrag") -> str:
    """Store a note in the OKTIMAS memory layer under the IronRAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ironrag_memory_search(query: str, namespace: str = "ironrag", k: int = 3) -> list:
    """Search OKTIMAS memory for IronRAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ironrag_get_info() -> dict:
    """Return IronRAG integration info for discovery/registry."""
    return {
        "name": "IronRAG",
        "repo": "https://github.com/mlimarenko/IronRAG",
        "license": "unverified",
        "kind": "adapter",
        "available": _IRONRAG_AVAILABLE,
        "load_error": _IRONRAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ironrag_available",
            "ironrag_memory_add",
            "ironrag_memory_search",
        ],
    }


__all__ = [
    "is_ironrag_available",
    "ironrag_memory_add",
    "ironrag_memory_search",
    "ironrag_get_info",
]

if _IRONRAG_AVAILABLE:
    _logger.info("IronRAG adapter configured")
else:
    _logger.debug("IronRAG adapter not configured")
