"""Meilisearch integration for OKTIMAS.

Meilisearch (MIT) [B250] — optional Python package bridge with OKTIMAS memory.
https://github.com/meilisearch/meilisearch

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MEILISEARCH_AVAILABLE = False
_MEILISEARCH_IMPORT_ERROR = None
try:
    import meilisearch  # type: ignore
    _MEILISEARCH_AVAILABLE = True
    _MEILISEARCH_IMPORT_ERROR = None
except Exception as exc:
    _MEILISEARCH_AVAILABLE = False
    _MEILISEARCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.meilisearch")
_ENV_REQUIRED = ('MEILISEARCH_URL',)


def is_meilisearch_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MEILISEARCH_AVAILABLE


def meilisearch_memory_add(text: str, namespace: str = "meilisearch") -> str:
    """Store a note in the OKTIMAS memory layer under the Meilisearch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meilisearch_memory_search(query: str, namespace: str = "meilisearch", k: int = 3) -> list:
    """Search OKTIMAS memory for Meilisearch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meilisearch_get_info() -> dict:
    """Return Meilisearch integration info for discovery/registry."""
    info = {
        "name": "Meilisearch",
        "repo": "https://github.com/meilisearch/meilisearch",
        "license": "MIT",
        "package": "meilisearch",
        "available": _MEILISEARCH_AVAILABLE,
        "load_error": _MEILISEARCH_IMPORT_ERROR,
        "capabilities": [
            "is_meilisearch_available",
            "meilisearch_memory_add",
            "meilisearch_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_meilisearch_available",
    "meilisearch_memory_add",
    "meilisearch_memory_search",
    "meilisearch_get_info",
]

if _MEILISEARCH_AVAILABLE:
    _logger.info("Meilisearch integration loaded")
else:
    _logger.debug("Meilisearch not available - no-op bridge")
