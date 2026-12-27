"""Ollama-RAG-Reranker integration for OKTIMAS.

Ollama-RAG-Reranker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/00200200/ollama-rag-reranker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OLLAMA_RAG_RERANKER_URL',)
_OLLAMA_RAG_RERANKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OLLAMA_RAG_RERANKER_ENDPOINT = _val
        break
_OLLAMA_RAG_RERANKER_AVAILABLE = bool(_OLLAMA_RAG_RERANKER_ENDPOINT)
_OLLAMA_RAG_RERANKER_IMPORT_ERROR = None if _OLLAMA_RAG_RERANKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ollama-RAG-Reranker adapter"
)


_logger = logging.getLogger("oktimas.ollama_rag_reranker")


def is_ollama_rag_reranker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OLLAMA_RAG_RERANKER_AVAILABLE


def ollama_rag_reranker_memory_add(text: str, namespace: str = "ollama_rag_reranker") -> str:
    """Store a note in the OKTIMAS memory layer under the Ollama-RAG-Reranker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ollama_rag_reranker_memory_search(query: str, namespace: str = "ollama_rag_reranker", k: int = 3) -> list:
    """Search OKTIMAS memory for Ollama-RAG-Reranker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ollama_rag_reranker_get_info() -> dict:
    """Return Ollama-RAG-Reranker integration info for discovery/registry."""
    return {
        "name": "Ollama-RAG-Reranker",
        "repo": "https://github.com/00200200/ollama-rag-reranker",
        "license": "unverified",
        "kind": "adapter",
        "available": _OLLAMA_RAG_RERANKER_AVAILABLE,
        "load_error": _OLLAMA_RAG_RERANKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ollama_rag_reranker_available",
            "ollama_rag_reranker_memory_add",
            "ollama_rag_reranker_memory_search",
        ],
    }


__all__ = [
    "is_ollama_rag_reranker_available",
    "ollama_rag_reranker_memory_add",
    "ollama_rag_reranker_memory_search",
    "ollama_rag_reranker_get_info",
]

if _OLLAMA_RAG_RERANKER_AVAILABLE:
    _logger.info("Ollama-RAG-Reranker adapter configured")
else:
    _logger.debug("Ollama-RAG-Reranker adapter not configured")
