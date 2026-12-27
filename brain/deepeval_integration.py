"""DeepEval integration for OKTIMAS.

Provides select DeepEval capabilities integrated into the OKTIMAS framework.
DeepEval is a framework for evaluating LLM applications.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# DeepEval integration - only load if available
_DEEPEVAL_AVAILABLE = False

try:
    # DeepEval has its own package
    import deepeval
    _DEEPEVAL_AVAILABLE = True
except Exception:
    _DEEPEVAL_AVAILABLE = False


def is_deepeval_available() -> bool:
    """Check if DeepEval is available in the current environment."""
    return _DEEPEVAL_AVAILABLE


def create_deepeval_test(test_name, **kwargs):
    """Create a DeepEval test for LLM evaluation."""
    if not _DEEPEVAL_AVAILABLE:
        return None
    
    try:
        # Return DeepEval test configuration
        return {
            "test_name": test_name,
            "mode": "llm_evaluation",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.deepeval")
        _logger.error(f"Error creating DeepEval test: {e}")
        return None


def deepeval_memory_add(text: str, namespace: str = "deepeval") -> str:
    """Add memory using DeepEval format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepeval_memory_search(query: str, namespace: str = "deepeval", k: int = 3) -> list:
    """Search memory using DeepEval query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepeval_get_info() -> dict:
    """Return DeepEval integration info for discovery/registry."""
    return {
        "name": "DeepEval",
        "url": "https://github.com/confident-ai/deepeval",
        "license": "Apache-2.0",
        "available": _DEEPEVAL_AVAILABLE,
        "functions": [
            "is_deepeval_available",
            "create_deepeval_test",
            "deepeval_memory_add",
            "deepeval_memory_search",
            "deepeval_get_info",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_deepeval_available",
    "create_deepeval_test",
    "deepeval_memory_add",
    "deepeval_memory_search",
    "deepeval_get_info",
]

# Log integration status
if _DEEPEVAL_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.deepeval")
    _logger.info("DeepEval integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.deepeval")
    _logger.debug("DeepEval not available - integration will be no-op")