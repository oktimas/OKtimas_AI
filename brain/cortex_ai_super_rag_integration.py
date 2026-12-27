"""CORTEX-AI-SUPER-RAG integration for OKTIMAS.

CORTEX-AI-SUPER-RAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SaiAkhil066/CORTEX-AI-SUPER-RAG

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CORTEX_AI_SUPER_RAG_URL',)
_CORTEX_AI_SUPER_RAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORTEX_AI_SUPER_RAG_ENDPOINT = _val
        break
_CORTEX_AI_SUPER_RAG_AVAILABLE = bool(_CORTEX_AI_SUPER_RAG_ENDPOINT)
_CORTEX_AI_SUPER_RAG_IMPORT_ERROR = None if _CORTEX_AI_SUPER_RAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CORTEX-AI-SUPER-RAG adapter"
)


_logger = logging.getLogger("oktimas.cortex_ai_super_rag")


def is_cortex_ai_super_rag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORTEX_AI_SUPER_RAG_AVAILABLE


def cortex_ai_super_rag_memory_add(text: str, namespace: str = "cortex_ai_super_rag") -> str:
    """Store a note in the OKTIMAS memory layer under the CORTEX-AI-SUPER-RAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cortex_ai_super_rag_memory_search(query: str, namespace: str = "cortex_ai_super_rag", k: int = 3) -> list:
    """Search OKTIMAS memory for CORTEX-AI-SUPER-RAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cortex_ai_super_rag_get_info() -> dict:
    """Return CORTEX-AI-SUPER-RAG integration info for discovery/registry."""
    return {
        "name": "CORTEX-AI-SUPER-RAG",
        "repo": "https://github.com/SaiAkhil066/CORTEX-AI-SUPER-RAG",
        "license": "unverified",
        "kind": "adapter",
        "available": _CORTEX_AI_SUPER_RAG_AVAILABLE,
        "load_error": _CORTEX_AI_SUPER_RAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cortex_ai_super_rag_available",
            "cortex_ai_super_rag_memory_add",
            "cortex_ai_super_rag_memory_search",
        ],
    }


__all__ = [
    "is_cortex_ai_super_rag_available",
    "cortex_ai_super_rag_memory_add",
    "cortex_ai_super_rag_memory_search",
    "cortex_ai_super_rag_get_info",
]

if _CORTEX_AI_SUPER_RAG_AVAILABLE:
    _logger.info("CORTEX-AI-SUPER-RAG adapter configured")
else:
    _logger.debug("CORTEX-AI-SUPER-RAG adapter not configured")
