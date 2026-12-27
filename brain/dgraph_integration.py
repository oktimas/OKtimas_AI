"""Dgraph integration for OKTIMAS.

Dgraph (Apache-2.0) [B264] — optional Python package bridge with OKTIMAS memory.
https://github.com/dgraph-io/dgraph

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DGRAPH_AVAILABLE = False
_DGRAPH_IMPORT_ERROR = None
try:
    import pydgraph  # type: ignore
    _DGRAPH_AVAILABLE = True
    _DGRAPH_IMPORT_ERROR = None
except Exception as exc:
    _DGRAPH_AVAILABLE = False
    _DGRAPH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dgraph")
_ENV_REQUIRED = ('DGRAPH_URL',)


def is_dgraph_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DGRAPH_AVAILABLE


def dgraph_memory_add(text: str, namespace: str = "dgraph") -> str:
    """Store a note in the OKTIMAS memory layer under the Dgraph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dgraph_memory_search(query: str, namespace: str = "dgraph", k: int = 3) -> list:
    """Search OKTIMAS memory for Dgraph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dgraph_get_info() -> dict:
    """Return Dgraph integration info for discovery/registry."""
    info = {
        "name": "Dgraph",
        "repo": "https://github.com/dgraph-io/dgraph",
        "license": "Apache-2.0",
        "package": "pydgraph",
        "available": _DGRAPH_AVAILABLE,
        "load_error": _DGRAPH_IMPORT_ERROR,
        "capabilities": [
            "is_dgraph_available",
            "dgraph_memory_add",
            "dgraph_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dgraph_available",
    "dgraph_memory_add",
    "dgraph_memory_search",
    "dgraph_get_info",
]

if _DGRAPH_AVAILABLE:
    _logger.info("Dgraph integration loaded")
else:
    _logger.debug("Dgraph not available - no-op bridge")
