"""Production-RAG integration for OKTIMAS.

Production-RAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/production-rag-assistant/production-rag-assistant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PRODUCTION_RAG_URL',)
_PRODUCTION_RAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PRODUCTION_RAG_ENDPOINT = _val
        break
_PRODUCTION_RAG_AVAILABLE = bool(_PRODUCTION_RAG_ENDPOINT)
_PRODUCTION_RAG_IMPORT_ERROR = None if _PRODUCTION_RAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Production-RAG adapter"
)


_logger = logging.getLogger("oktimas.production_rag")


def is_production_rag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PRODUCTION_RAG_AVAILABLE


def production_rag_memory_add(text: str, namespace: str = "production_rag") -> str:
    """Store a note in the OKTIMAS memory layer under the Production-RAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def production_rag_memory_search(query: str, namespace: str = "production_rag", k: int = 3) -> list:
    """Search OKTIMAS memory for Production-RAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def production_rag_get_info() -> dict:
    """Return Production-RAG integration info for discovery/registry."""
    return {
        "name": "Production-RAG",
        "repo": "https://github.com/production-rag-assistant/production-rag-assistant",
        "license": "unverified",
        "kind": "adapter",
        "available": _PRODUCTION_RAG_AVAILABLE,
        "load_error": _PRODUCTION_RAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_production_rag_available",
            "production_rag_memory_add",
            "production_rag_memory_search",
        ],
    }


__all__ = [
    "is_production_rag_available",
    "production_rag_memory_add",
    "production_rag_memory_search",
    "production_rag_get_info",
]

if _PRODUCTION_RAG_AVAILABLE:
    _logger.info("Production-RAG adapter configured")
else:
    _logger.debug("Production-RAG adapter not configured")
