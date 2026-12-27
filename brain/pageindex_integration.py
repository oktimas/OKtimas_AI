"""PageIndex integration for OKTIMAS.

PageIndex (MIT) [5] — optional Python package bridge with OKTIMAS memory.
https://github.com/VectifyAI/PageIndex

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PAGEINDEX_AVAILABLE = False
_PAGEINDEX_IMPORT_ERROR = None
try:
    import pageindex  # type: ignore
    _PAGEINDEX_AVAILABLE = True
    _PAGEINDEX_IMPORT_ERROR = None
except BaseException as exc:
    _PAGEINDEX_AVAILABLE = False
    _PAGEINDEX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pageindex")
_ENV_REQUIRED = ('PAGEINDEX_URL',)


def is_pageindex_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PAGEINDEX_AVAILABLE


def pageindex_memory_add(text: str, namespace: str = "pageindex") -> str:
    """Store a note in the OKTIMAS memory layer under the PageIndex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pageindex_memory_search(query: str, namespace: str = "pageindex", k: int = 3) -> list:
    """Search OKTIMAS memory for PageIndex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pageindex_get_info() -> dict:
    """Return PageIndex integration info for discovery/registry."""
    info = {
        "name": "PageIndex",
        "repo": "https://github.com/VectifyAI/PageIndex",
        "license": "MIT",
        "package": "pageindex",
        "available": _PAGEINDEX_AVAILABLE,
        "load_error": _PAGEINDEX_IMPORT_ERROR,
        "capabilities": [
            "is_pageindex_available",
            "pageindex_memory_add",
            "pageindex_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pageindex_available",
    "pageindex_memory_add",
    "pageindex_memory_search",
    "pageindex_get_info",
]

if _PAGEINDEX_AVAILABLE:
    _logger.info("PageIndex integration loaded")
else:
    _logger.debug("PageIndex not available - no-op bridge")
