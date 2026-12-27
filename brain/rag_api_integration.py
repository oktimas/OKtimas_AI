"""RAG-API integration for OKTIMAS.

RAG-API (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LibreChat-AI/rag-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAG_API_URL',)
_RAG_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAG_API_ENDPOINT = _val
        break
_RAG_API_AVAILABLE = bool(_RAG_API_ENDPOINT)
_RAG_API_IMPORT_ERROR = None if _RAG_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RAG-API adapter"
)


_logger = logging.getLogger("oktimas.rag_api")


def is_rag_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAG_API_AVAILABLE


def rag_api_memory_add(text: str, namespace: str = "rag_api") -> str:
    """Store a note in the OKTIMAS memory layer under the RAG-API namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rag_api_memory_search(query: str, namespace: str = "rag_api", k: int = 3) -> list:
    """Search OKTIMAS memory for RAG-API notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rag_api_get_info() -> dict:
    """Return RAG-API integration info for discovery/registry."""
    return {
        "name": "RAG-API",
        "repo": "https://github.com/LibreChat-AI/rag-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAG_API_AVAILABLE,
        "load_error": _RAG_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rag_api_available",
            "rag_api_memory_add",
            "rag_api_memory_search",
        ],
    }


__all__ = [
    "is_rag_api_available",
    "rag_api_memory_add",
    "rag_api_memory_search",
    "rag_api_get_info",
]

if _RAG_API_AVAILABLE:
    _logger.info("RAG-API adapter configured")
else:
    _logger.debug("RAG-API adapter not configured")
