"""Semantic Router integration for OKTIMAS.

Semantic Router (MIT) [B25] — optional Python package bridge with OKTIMAS memory.
https://github.com/aurelio-labs/semantic-router

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SEMANTIC_ROUTER_AVAILABLE = False
_SEMANTIC_ROUTER_IMPORT_ERROR = None
try:
    import semantic_router  # type: ignore
    _SEMANTIC_ROUTER_AVAILABLE = True
    _SEMANTIC_ROUTER_IMPORT_ERROR = None
except Exception as exc:
    _SEMANTIC_ROUTER_AVAILABLE = False
    _SEMANTIC_ROUTER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.semantic_router")
_ENV_REQUIRED = ()


def is_semantic_router_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SEMANTIC_ROUTER_AVAILABLE


def semantic_router_memory_add(text: str, namespace: str = "semantic_router") -> str:
    """Store a note in the OKTIMAS memory layer under the Semantic Router namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def semantic_router_memory_search(query: str, namespace: str = "semantic_router", k: int = 3) -> list:
    """Search OKTIMAS memory for Semantic Router notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def semantic_router_get_info() -> dict:
    """Return Semantic Router integration info for discovery/registry."""
    info = {
        "name": "Semantic Router",
        "repo": "https://github.com/aurelio-labs/semantic-router",
        "license": "MIT",
        "package": "semantic-router",
        "available": _SEMANTIC_ROUTER_AVAILABLE,
        "load_error": _SEMANTIC_ROUTER_IMPORT_ERROR,
        "capabilities": [
            "is_semantic_router_available",
            "semantic_router_memory_add",
            "semantic_router_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_semantic_router_available",
    "semantic_router_memory_add",
    "semantic_router_memory_search",
    "semantic_router_get_info",
]

if _SEMANTIC_ROUTER_AVAILABLE:
    _logger.info("Semantic Router integration loaded")
else:
    _logger.debug("Semantic Router not available - no-op bridge")
