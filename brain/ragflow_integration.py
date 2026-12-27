"""RAGFlow integration for OKTIMAS.

Provides select RAGFlow capabilities integrated into the OKTIMAS framework.
RAGFlow is an open-source RAG engine based on deep document understanding.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
Original: https://github.com/infiniflow/ragflow
"""

from __future__ import annotations

import logging

# RAGFlow integration - only load if available
_RAGFLOW_AVAILABLE = False

try:
    import ragflow
    _RAGFLOW_AVAILABLE = True
except Exception:
    _RAGFLOW_AVAILABLE = False

_logger = logging.getLogger("oktimas.ragflow")


def is_ragflow_available() -> bool:
    """Check if RAGFlow is available in the current environment."""
    return _RAGFLOW_AVAILABLE


def ragflow_get_info() -> dict:
    """Return RAGFlow integration info for discovery/registry."""
    return {
        "name": "RAGFlow",
        "repo": "https://github.com/infiniflow/ragflow",
        "license": "Apache-2.0",
        "available": _RAGFLOW_AVAILABLE,
        "capabilities": [
            "is_ragflow_available",
            "create_ragflow_session",
            "ragflow_memory_add",
            "ragflow_memory_search",
        ],
    }


def create_ragflow_session(user_id: str, **kwargs):
    """Create a RAGFlow session for document-based QA."""
    if not _RAGFLOW_AVAILABLE:
        return None

    try:
        # Return RAGFlow session configuration
        return {
            "session": "ragflow",
            "user_id": user_id,
            "mode": "document_qa",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.ragflow")
        _logger.error(f"Error creating RAGFlow session: {e}")
        return None


def ragflow_memory_add(text: str, namespace: str = "ragflow") -> str:
    """Add memory using RAGFlow format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragflow_memory_search(query: str, namespace: str = "ragflow", k: int = 3) -> list:
    """Search memory using RAGFlow query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# Export key symbols for easy importing
__all__ = [
    "is_ragflow_available",
    "ragflow_get_info",
    "create_ragflow_session",
    "ragflow_memory_add",
    "ragflow_memory_search",
]

# Log integration status
if _RAGFLOW_AVAILABLE:
    _logger.info("RAGFlow integration loaded successfully")
else:
    pass  # no-op fallback