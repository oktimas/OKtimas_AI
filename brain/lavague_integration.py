"""LaVague integration for OKTIMAS.

LaVague (Apache-2.0) [B74] — optional Python package bridge with OKTIMAS memory.
https://github.com/lavague-ai/LaVague

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LAVAGUE_AVAILABLE = False
_LAVAGUE_IMPORT_ERROR = None
try:
    import lavague  # type: ignore
    _LAVAGUE_AVAILABLE = True
    _LAVAGUE_IMPORT_ERROR = None
except Exception as exc:
    _LAVAGUE_AVAILABLE = False
    _LAVAGUE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lavague")
_ENV_REQUIRED = ()


def is_lavague_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LAVAGUE_AVAILABLE


def lavague_memory_add(text: str, namespace: str = "lavague") -> str:
    """Store a note in the OKTIMAS memory layer under the LaVague namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lavague_memory_search(query: str, namespace: str = "lavague", k: int = 3) -> list:
    """Search OKTIMAS memory for LaVague notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lavague_get_info() -> dict:
    """Return LaVague integration info for discovery/registry."""
    info = {
        "name": "LaVague",
        "repo": "https://github.com/lavague-ai/LaVague",
        "license": "Apache-2.0",
        "package": "lavague",
        "available": _LAVAGUE_AVAILABLE,
        "load_error": _LAVAGUE_IMPORT_ERROR,
        "capabilities": [
            "is_lavague_available",
            "lavague_memory_add",
            "lavague_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lavague_available",
    "lavague_memory_add",
    "lavague_memory_search",
    "lavague_get_info",
]

if _LAVAGUE_AVAILABLE:
    _logger.info("LaVague integration loaded")
else:
    _logger.debug("LaVague not available - no-op bridge")
