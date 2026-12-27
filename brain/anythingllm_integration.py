"""AnythingLLM integration for OKTIMAS.

Provides AnythingLLM capabilities integrated into the OKTIMAS framework.
All-in-one AI app for documents

License: MIT (integrated as optional dependency)
Original: https://github.com/Mintplex-Labs/anything-llm
"""

from __future__ import annotations

import logging
import os

# AnythingLLM integration - only load if available
_ANYTHINGLLM_AVAILABLE = False
_ANYTHINGLLM_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_ANYTHINGLLM_AVAILABLE = False
_ANYTHINGLLM_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.anythingllm")


def is_anythingllm_available() -> bool:
    """Check if AnythingLLM is available in the current environment."""
    return _ANYTHINGLLM_AVAILABLE


def anythingllm_memory_add(text: str, namespace: str = "anythingllm") -> str:
    """Add memory using AnythingLLM namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anythingllm_memory_search(query: str, namespace: str = "anythingllm", k: int = 3) -> list:
    """Search memory using AnythingLLM query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anythingllm_get_info() -> dict:
    """Return AnythingLLM integration info for discovery/registry."""
    info = {
        "name": "AnythingLLM",
        "repo": "https://github.com/Mintplex-Labs/anything-llm",
        "license": "MIT",
        "available": _ANYTHINGLLM_AVAILABLE,
        "load_error": _ANYTHINGLLM_IMPORT_ERROR,
        "capabilities": [
            "is_anythingllm_available",
            "anythingllm_memory_add",
            "anythingllm_memory_search",
        ],
    }
    info["env_required"] = ['ANYTHINGLLM_URL', 'ANYTHINGLLM_API_KEY']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['ANYTHINGLLM_URL', 'ANYTHINGLLM_API_KEY']}
    return info


__all__ = [
    "is_anythingllm_available",
    "anythingllm_memory_add",
    "anythingllm_memory_search",
    "anythingllm_get_info",
]

if _ANYTHINGLLM_AVAILABLE:
    _logger.info("AnythingLLM integration loaded successfully")
else:
    _logger.debug("AnythingLLM not available - integration will be no-op")
