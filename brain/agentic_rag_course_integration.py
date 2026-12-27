"""Agentic-RAG-Course integration for OKTIMAS.

Agentic-RAG-Course (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/production-agentic-rag-course/production-agentic-rag-course

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTIC_RAG_COURSE_URL',)
_AGENTIC_RAG_COURSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTIC_RAG_COURSE_ENDPOINT = _val
        break
_AGENTIC_RAG_COURSE_AVAILABLE = bool(_AGENTIC_RAG_COURSE_ENDPOINT)
_AGENTIC_RAG_COURSE_IMPORT_ERROR = None if _AGENTIC_RAG_COURSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agentic-RAG-Course adapter"
)


_logger = logging.getLogger("oktimas.agentic_rag_course")


def is_agentic_rag_course_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTIC_RAG_COURSE_AVAILABLE


def agentic_rag_course_memory_add(text: str, namespace: str = "agentic_rag_course") -> str:
    """Store a note in the OKTIMAS memory layer under the Agentic-RAG-Course namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentic_rag_course_memory_search(query: str, namespace: str = "agentic_rag_course", k: int = 3) -> list:
    """Search OKTIMAS memory for Agentic-RAG-Course notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentic_rag_course_get_info() -> dict:
    """Return Agentic-RAG-Course integration info for discovery/registry."""
    return {
        "name": "Agentic-RAG-Course",
        "repo": "https://github.com/production-agentic-rag-course/production-agentic-rag-course",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTIC_RAG_COURSE_AVAILABLE,
        "load_error": _AGENTIC_RAG_COURSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentic_rag_course_available",
            "agentic_rag_course_memory_add",
            "agentic_rag_course_memory_search",
        ],
    }


__all__ = [
    "is_agentic_rag_course_available",
    "agentic_rag_course_memory_add",
    "agentic_rag_course_memory_search",
    "agentic_rag_course_get_info",
]

if _AGENTIC_RAG_COURSE_AVAILABLE:
    _logger.info("Agentic-RAG-Course adapter configured")
else:
    _logger.debug("Agentic-RAG-Course adapter not configured")
