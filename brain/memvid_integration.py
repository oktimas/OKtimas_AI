"""memvid integration for OKTIMAS.

memvid (Apache-2.0) [19] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/memvid/memvid

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMVID_URL',)
_MEMVID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMVID_ENDPOINT = _val
        break
_MEMVID_AVAILABLE = bool(_MEMVID_ENDPOINT)
_MEMVID_IMPORT_ERROR = None if _MEMVID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the memvid adapter"
)


_logger = logging.getLogger("oktimas.memvid")


def is_memvid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMVID_AVAILABLE


def memvid_memory_add(text: str, namespace: str = "memvid") -> str:
    """Store a note in the OKTIMAS memory layer under the memvid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memvid_memory_search(query: str, namespace: str = "memvid", k: int = 3) -> list:
    """Search OKTIMAS memory for memvid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memvid_get_info() -> dict:
    """Return memvid integration info for discovery/registry."""
    return {
        "name": "memvid",
        "repo": "https://github.com/memvid/memvid",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _MEMVID_AVAILABLE,
        "load_error": _MEMVID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memvid_available",
            "memvid_memory_add",
            "memvid_memory_search",
        ],
    }


__all__ = [
    "is_memvid_available",
    "memvid_memory_add",
    "memvid_memory_search",
    "memvid_get_info",
]

if _MEMVID_AVAILABLE:
    _logger.info("memvid adapter configured")
else:
    _logger.debug("memvid adapter not configured")
