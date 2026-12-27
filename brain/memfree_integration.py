"""memfree integration for OKTIMAS.

memfree (MIT) [52] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/memfreeme/memfree

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMFREE_URL',)
_MEMFREE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMFREE_ENDPOINT = _val
        break
_MEMFREE_AVAILABLE = bool(_MEMFREE_ENDPOINT)
_MEMFREE_IMPORT_ERROR = None if _MEMFREE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the memfree adapter"
)


_logger = logging.getLogger("oktimas.memfree")


def is_memfree_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMFREE_AVAILABLE


def memfree_memory_add(text: str, namespace: str = "memfree") -> str:
    """Store a note in the OKTIMAS memory layer under the memfree namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memfree_memory_search(query: str, namespace: str = "memfree", k: int = 3) -> list:
    """Search OKTIMAS memory for memfree notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memfree_get_info() -> dict:
    """Return memfree integration info for discovery/registry."""
    return {
        "name": "memfree",
        "repo": "https://github.com/memfreeme/memfree",
        "license": "MIT",
        "kind": "adapter",
        "available": _MEMFREE_AVAILABLE,
        "load_error": _MEMFREE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memfree_available",
            "memfree_memory_add",
            "memfree_memory_search",
        ],
    }


__all__ = [
    "is_memfree_available",
    "memfree_memory_add",
    "memfree_memory_search",
    "memfree_get_info",
]

if _MEMFREE_AVAILABLE:
    _logger.info("memfree adapter configured")
else:
    _logger.debug("memfree adapter not configured")
