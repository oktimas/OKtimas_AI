"""OWL integration for OKTIMAS.

Provides OWL capabilities integrated into the OKTIMAS framework.
Optimized Workforce Learning multi-agent framework

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/camel-ai/owl
"""

from __future__ import annotations

import logging
import os

# OWL integration - only load if available
_OWL_AVAILABLE = False
_OWL_IMPORT_ERROR = None
try:
    import owl
    import camel
    _OWL_AVAILABLE = True
    _OWL_IMPORT_ERROR = None
except Exception as exc:
    _OWL_AVAILABLE = False
    _OWL_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.owl")


def is_owl_available() -> bool:
    """Check if OWL is available in the current environment."""
    return _OWL_AVAILABLE


def owl_memory_add(text: str, namespace: str = "owl") -> str:
    """Add memory using OWL namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def owl_memory_search(query: str, namespace: str = "owl", k: int = 3) -> list:
    """Search memory using OWL query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def owl_get_info() -> dict:
    """Return OWL integration info for discovery/registry."""
    info = {
        "name": "OWL",
        "repo": "https://github.com/camel-ai/owl",
        "license": "Apache-2.0",
        "available": _OWL_AVAILABLE,
        "load_error": _OWL_IMPORT_ERROR,
        "capabilities": [
            "is_owl_available",
            "owl_memory_add",
            "owl_memory_search",
        ],
    }

    return info


__all__ = [
    "is_owl_available",
    "owl_memory_add",
    "owl_memory_search",
    "owl_get_info",
]

if _OWL_AVAILABLE:
    _logger.info("OWL integration loaded successfully")
else:
    _logger.debug("OWL not available - integration will be no-op")
