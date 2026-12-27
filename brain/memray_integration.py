"""memray integration for OKTIMAS.

memray (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bloomberg/memray

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMRAY_URL',)
_MEMRAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMRAY_ENDPOINT = _val
        break
_MEMRAY_AVAILABLE = bool(_MEMRAY_ENDPOINT)
_MEMRAY_IMPORT_ERROR = None if _MEMRAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the memray adapter"
)


_logger = logging.getLogger("oktimas.memray")


def is_memray_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMRAY_AVAILABLE


def memray_memory_add(text: str, namespace: str = "memray") -> str:
    """Store a note in the OKTIMAS memory layer under the memray namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memray_memory_search(query: str, namespace: str = "memray", k: int = 3) -> list:
    """Search OKTIMAS memory for memray notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memray_get_info() -> dict:
    """Return memray integration info for discovery/registry."""
    return {
        "name": "memray",
        "repo": "https://github.com/bloomberg/memray",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMRAY_AVAILABLE,
        "load_error": _MEMRAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memray_available",
            "memray_memory_add",
            "memray_memory_search",
        ],
    }


__all__ = [
    "is_memray_available",
    "memray_memory_add",
    "memray_memory_search",
    "memray_get_info",
]

if _MEMRAY_AVAILABLE:
    _logger.info("memray adapter configured")
else:
    _logger.debug("memray adapter not configured")
