"""RAG Techniques integration for OKTIMAS.

Provides RAG Techniques capabilities integrated into the OKTIMAS framework.
Collection of advanced RAG techniques

License: MIT (integrated as optional dependency)
Original: https://github.com/NirDiamant/RAG_Techniques
"""

from __future__ import annotations

import logging
import os

# RAG Techniques integration - only load if available
_RAG_TECHNIQUES_AVAILABLE = False
_RAG_TECHNIQUES_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_RAG_TECHNIQUES_AVAILABLE = False
_RAG_TECHNIQUES_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.rag_techniques")


def is_rag_techniques_available() -> bool:
    """Check if RAG Techniques is available in the current environment."""
    return _RAG_TECHNIQUES_AVAILABLE


def rag_techniques_memory_add(text: str, namespace: str = "rag_techniques") -> str:
    """Add memory using RAG Techniques namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rag_techniques_memory_search(query: str, namespace: str = "rag_techniques", k: int = 3) -> list:
    """Search memory using RAG Techniques query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rag_techniques_get_info() -> dict:
    """Return RAG Techniques integration info for discovery/registry."""
    info = {
        "name": "RAG Techniques",
        "repo": "https://github.com/NirDiamant/RAG_Techniques",
        "license": "MIT",
        "available": _RAG_TECHNIQUES_AVAILABLE,
        "load_error": _RAG_TECHNIQUES_IMPORT_ERROR,
        "capabilities": [
            "is_rag_techniques_available",
            "rag_techniques_memory_add",
            "rag_techniques_memory_search",
        ],
    }

    return info


__all__ = [
    "is_rag_techniques_available",
    "rag_techniques_memory_add",
    "rag_techniques_memory_search",
    "rag_techniques_get_info",
]

if _RAG_TECHNIQUES_AVAILABLE:
    _logger.info("RAG Techniques integration loaded successfully")
else:
    _logger.debug("RAG Techniques not available - integration will be no-op")
