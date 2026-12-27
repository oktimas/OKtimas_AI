"""GraphCast integration for OKTIMAS.

GraphCast (unverified) [839] — optional Python package bridge with OKTIMAS memory.
https://github.com/google-deepmind/weathernext

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GRAPHCAST_AVAILABLE = False
_GRAPHCAST_IMPORT_ERROR = None
try:
    import graphcast  # type: ignore
    _GRAPHCAST_AVAILABLE = True
    _GRAPHCAST_IMPORT_ERROR = None
except BaseException as exc:
    _GRAPHCAST_AVAILABLE = False
    _GRAPHCAST_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.graphcast")
_ENV_REQUIRED = ()


def is_graphcast_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GRAPHCAST_AVAILABLE


def graphcast_memory_add(text: str, namespace: str = "graphcast") -> str:
    """Store a note in the OKTIMAS memory layer under the GraphCast namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def graphcast_memory_search(query: str, namespace: str = "graphcast", k: int = 3) -> list:
    """Search OKTIMAS memory for GraphCast notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def graphcast_get_info() -> dict:
    """Return GraphCast integration info for discovery/registry."""
    info = {
        "name": "GraphCast",
        "repo": "https://github.com/google-deepmind/weathernext",
        "license": "unverified",
        "package": "graphcast",
        "available": _GRAPHCAST_AVAILABLE,
        "load_error": _GRAPHCAST_IMPORT_ERROR,
        "capabilities": [
            "is_graphcast_available",
            "graphcast_memory_add",
            "graphcast_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_graphcast_available",
    "graphcast_memory_add",
    "graphcast_memory_search",
    "graphcast_get_info",
]

if _GRAPHCAST_AVAILABLE:
    _logger.info("GraphCast integration loaded")
else:
    _logger.debug("GraphCast not available - no-op bridge")
