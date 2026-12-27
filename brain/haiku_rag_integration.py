"""haiku.rag integration for OKTIMAS.

haiku.rag (MIT) [149] — optional Python package bridge with OKTIMAS memory.
https://github.com/ggozad/haiku.rag

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HAIKU_RAG_AVAILABLE = False
_HAIKU_RAG_IMPORT_ERROR = None
try:
    import haiku_rag  # type: ignore
    _HAIKU_RAG_AVAILABLE = True
    _HAIKU_RAG_IMPORT_ERROR = None
except BaseException as exc:
    _HAIKU_RAG_AVAILABLE = False
    _HAIKU_RAG_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.haiku_rag")
_ENV_REQUIRED = ('HAIKU_RAG_URL',)


def is_haiku_rag_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HAIKU_RAG_AVAILABLE


def haiku_rag_memory_add(text: str, namespace: str = "haiku_rag") -> str:
    """Store a note in the OKTIMAS memory layer under the haiku.rag namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def haiku_rag_memory_search(query: str, namespace: str = "haiku_rag", k: int = 3) -> list:
    """Search OKTIMAS memory for haiku.rag notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def haiku_rag_get_info() -> dict:
    """Return haiku.rag integration info for discovery/registry."""
    info = {
        "name": "haiku.rag",
        "repo": "https://github.com/ggozad/haiku.rag",
        "license": "MIT",
        "package": "haiku.rag",
        "available": _HAIKU_RAG_AVAILABLE,
        "load_error": _HAIKU_RAG_IMPORT_ERROR,
        "capabilities": [
            "is_haiku_rag_available",
            "haiku_rag_memory_add",
            "haiku_rag_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_haiku_rag_available",
    "haiku_rag_memory_add",
    "haiku_rag_memory_search",
    "haiku_rag_get_info",
]

if _HAIKU_RAG_AVAILABLE:
    _logger.info("haiku.rag integration loaded")
else:
    _logger.debug("haiku.rag not available - no-op bridge")
