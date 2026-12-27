"""cursor integration for OKTIMAS.

cursor (unverified) [36] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cursor/cursor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CURSOR_URL',)
_CURSOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CURSOR_ENDPOINT = _val
        break
_CURSOR_AVAILABLE = bool(_CURSOR_ENDPOINT)
_CURSOR_IMPORT_ERROR = None if _CURSOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cursor adapter"
)


_logger = logging.getLogger("oktimas.cursor")


def is_cursor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CURSOR_AVAILABLE


def cursor_memory_add(text: str, namespace: str = "cursor") -> str:
    """Store a note in the OKTIMAS memory layer under the cursor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cursor_memory_search(query: str, namespace: str = "cursor", k: int = 3) -> list:
    """Search OKTIMAS memory for cursor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cursor_get_info() -> dict:
    """Return cursor integration info for discovery/registry."""
    return {
        "name": "cursor",
        "repo": "https://github.com/cursor/cursor",
        "license": "unverified",
        "kind": "adapter",
        "available": _CURSOR_AVAILABLE,
        "load_error": _CURSOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cursor_available",
            "cursor_memory_add",
            "cursor_memory_search",
        ],
    }


__all__ = [
    "is_cursor_available",
    "cursor_memory_add",
    "cursor_memory_search",
    "cursor_get_info",
]

if _CURSOR_AVAILABLE:
    _logger.info("cursor adapter configured")
else:
    _logger.debug("cursor adapter not configured")
