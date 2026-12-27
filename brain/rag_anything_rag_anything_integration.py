"""RAG-Anything integration for OKTIMAS.

RAG-Anything (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rag-anything/rag-anything

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAG_ANYTHING_RAG_ANYTHING_URL',)
_RAG_ANYTHING_RAG_ANYTHING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAG_ANYTHING_RAG_ANYTHING_ENDPOINT = _val
        break
_RAG_ANYTHING_RAG_ANYTHING_AVAILABLE = bool(_RAG_ANYTHING_RAG_ANYTHING_ENDPOINT)
_RAG_ANYTHING_RAG_ANYTHING_IMPORT_ERROR = None if _RAG_ANYTHING_RAG_ANYTHING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RAG-Anything adapter"
)


_logger = logging.getLogger("oktimas.rag_anything_rag_anything")


def is_rag_anything_rag_anything_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAG_ANYTHING_RAG_ANYTHING_AVAILABLE


def rag_anything_rag_anything_memory_add(text: str, namespace: str = "rag_anything_rag_anything") -> str:
    """Store a note in the OKTIMAS memory layer under the RAG-Anything namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rag_anything_rag_anything_memory_search(query: str, namespace: str = "rag_anything_rag_anything", k: int = 3) -> list:
    """Search OKTIMAS memory for RAG-Anything notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rag_anything_rag_anything_get_info() -> dict:
    """Return RAG-Anything integration info for discovery/registry."""
    return {
        "name": "RAG-Anything",
        "repo": "https://github.com/rag-anything/rag-anything",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAG_ANYTHING_RAG_ANYTHING_AVAILABLE,
        "load_error": _RAG_ANYTHING_RAG_ANYTHING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rag_anything_rag_anything_available",
            "rag_anything_rag_anything_memory_add",
            "rag_anything_rag_anything_memory_search",
        ],
    }


__all__ = [
    "is_rag_anything_rag_anything_available",
    "rag_anything_rag_anything_memory_add",
    "rag_anything_rag_anything_memory_search",
    "rag_anything_rag_anything_get_info",
]

if _RAG_ANYTHING_RAG_ANYTHING_AVAILABLE:
    _logger.info("RAG-Anything adapter configured")
else:
    _logger.debug("RAG-Anything adapter not configured")
