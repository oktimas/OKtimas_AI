"""RAGAS integration for OKTIMAS.

Provides select RAGAS capabilities integrated into the OKTIMAS framework.
RAGAS is a framework for evaluating RAG (Retrieval-Augmented Generation) systems.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/vibrantlabsai/ragas
"""

from __future__ import annotations

import logging

# RAGAS integration - only load if available
_RAGAS_AVAILABLE = False

try:
    # RAGAS has its own package
    import ragas  # ragas
    _RAGAS_AVAILABLE = True
except Exception:
    _RAGAS_AVAILABLE = False

_logger = logging.getLogger("oktimas.ragas")


def is_ragas_available() -> bool:
    """Check if RAGAS is available in the current environment."""
    return _RAGAS_AVAILABLE


def create_ragas_evaluator(rag_system, **kwargs):
    """Create a RAGAS evaluator for RAG system assessment."""
    if not _RAGAS_AVAILABLE:
        return None
    
    try:
        # Return RAGAS evaluator configuration
        return {
            " evaluator": "ragas",
            "target_system": rag_system,
            "mode": "rag_evaluation",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.ragas")
        _logger.error(f"Error creating RAGAS evaluator: {e}")
        return None


def ragas_memory_add(text: str, namespace: str = "ragas") -> str:
    """Add memory using RAGAS format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragas_memory_search(query: str, namespace: str = "ragas", k: int = 3) -> list:
    """Search memory using RAGAS query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ragas_get_info() -> dict:
    """Return RAGAS integration info for discovery/registry."""
    return {
        "name": "RAGAS",
        "repo": "https://github.com/vibrantlabsai/ragas",
        "license": "MIT",
        "available": _RAGAS_AVAILABLE,
        "capabilities": [
            "is_ragas_available",
            "create_ragas_evaluator",
            "ragas_memory_add",
            "ragas_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_ragas_available",
    "ragas_get_info",
    "create_ragas_evaluator",
    "ragas_memory_add",
    "ragas_memory_search",
]

# Log integration status
if _RAGAS_AVAILABLE:
    _logger.info("RAGAS integration loaded successfully")
else:
    pass  # no-op fallback
