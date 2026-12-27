"""Industrial-RAG integration for OKTIMAS.

Industrial-RAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/industrial-general-rag/industrial-general-rag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INDUSTRIAL_RAG_URL',)
_INDUSTRIAL_RAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INDUSTRIAL_RAG_ENDPOINT = _val
        break
_INDUSTRIAL_RAG_AVAILABLE = bool(_INDUSTRIAL_RAG_ENDPOINT)
_INDUSTRIAL_RAG_IMPORT_ERROR = None if _INDUSTRIAL_RAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Industrial-RAG adapter"
)


_logger = logging.getLogger("oktimas.industrial_rag")


def is_industrial_rag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INDUSTRIAL_RAG_AVAILABLE


def industrial_rag_memory_add(text: str, namespace: str = "industrial_rag") -> str:
    """Store a note in the OKTIMAS memory layer under the Industrial-RAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def industrial_rag_memory_search(query: str, namespace: str = "industrial_rag", k: int = 3) -> list:
    """Search OKTIMAS memory for Industrial-RAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def industrial_rag_get_info() -> dict:
    """Return Industrial-RAG integration info for discovery/registry."""
    return {
        "name": "Industrial-RAG",
        "repo": "https://github.com/industrial-general-rag/industrial-general-rag",
        "license": "unverified",
        "kind": "adapter",
        "available": _INDUSTRIAL_RAG_AVAILABLE,
        "load_error": _INDUSTRIAL_RAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_industrial_rag_available",
            "industrial_rag_memory_add",
            "industrial_rag_memory_search",
        ],
    }


__all__ = [
    "is_industrial_rag_available",
    "industrial_rag_memory_add",
    "industrial_rag_memory_search",
    "industrial_rag_get_info",
]

if _INDUSTRIAL_RAG_AVAILABLE:
    _logger.info("Industrial-RAG adapter configured")
else:
    _logger.debug("Industrial-RAG adapter not configured")
