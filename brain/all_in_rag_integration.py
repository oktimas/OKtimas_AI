"""All-in-RAG integration for OKTIMAS.

All-in-RAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/all-in-rag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALL_IN_RAG_URL',)
_ALL_IN_RAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALL_IN_RAG_ENDPOINT = _val
        break
_ALL_IN_RAG_AVAILABLE = bool(_ALL_IN_RAG_ENDPOINT)
_ALL_IN_RAG_IMPORT_ERROR = None if _ALL_IN_RAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the All-in-RAG adapter"
)


_logger = logging.getLogger("oktimas.all_in_rag")


def is_all_in_rag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALL_IN_RAG_AVAILABLE


def all_in_rag_memory_add(text: str, namespace: str = "all_in_rag") -> str:
    """Store a note in the OKTIMAS memory layer under the All-in-RAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def all_in_rag_memory_search(query: str, namespace: str = "all_in_rag", k: int = 3) -> list:
    """Search OKTIMAS memory for All-in-RAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def all_in_rag_get_info() -> dict:
    """Return All-in-RAG integration info for discovery/registry."""
    return {
        "name": "All-in-RAG",
        "repo": "https://github.com/datawhalechina/all-in-rag",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALL_IN_RAG_AVAILABLE,
        "load_error": _ALL_IN_RAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_all_in_rag_available",
            "all_in_rag_memory_add",
            "all_in_rag_memory_search",
        ],
    }


__all__ = [
    "is_all_in_rag_available",
    "all_in_rag_memory_add",
    "all_in_rag_memory_search",
    "all_in_rag_get_info",
]

if _ALL_IN_RAG_AVAILABLE:
    _logger.info("All-in-RAG adapter configured")
else:
    _logger.debug("All-in-RAG adapter not configured")
