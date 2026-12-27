"""Knowledge-RAG integration for OKTIMAS.

Knowledge-RAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lyonzin/knowledge-rag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KNOWLEDGE_RAG_URL',)
_KNOWLEDGE_RAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KNOWLEDGE_RAG_ENDPOINT = _val
        break
_KNOWLEDGE_RAG_AVAILABLE = bool(_KNOWLEDGE_RAG_ENDPOINT)
_KNOWLEDGE_RAG_IMPORT_ERROR = None if _KNOWLEDGE_RAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Knowledge-RAG adapter"
)


_logger = logging.getLogger("oktimas.knowledge_rag")


def is_knowledge_rag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KNOWLEDGE_RAG_AVAILABLE


def knowledge_rag_memory_add(text: str, namespace: str = "knowledge_rag") -> str:
    """Store a note in the OKTIMAS memory layer under the Knowledge-RAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def knowledge_rag_memory_search(query: str, namespace: str = "knowledge_rag", k: int = 3) -> list:
    """Search OKTIMAS memory for Knowledge-RAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def knowledge_rag_get_info() -> dict:
    """Return Knowledge-RAG integration info for discovery/registry."""
    return {
        "name": "Knowledge-RAG",
        "repo": "https://github.com/lyonzin/knowledge-rag",
        "license": "unverified",
        "kind": "adapter",
        "available": _KNOWLEDGE_RAG_AVAILABLE,
        "load_error": _KNOWLEDGE_RAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_knowledge_rag_available",
            "knowledge_rag_memory_add",
            "knowledge_rag_memory_search",
        ],
    }


__all__ = [
    "is_knowledge_rag_available",
    "knowledge_rag_memory_add",
    "knowledge_rag_memory_search",
    "knowledge_rag_get_info",
]

if _KNOWLEDGE_RAG_AVAILABLE:
    _logger.info("Knowledge-RAG adapter configured")
else:
    _logger.debug("Knowledge-RAG adapter not configured")
