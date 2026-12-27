"""BookStack integration for OKTIMAS.

BookStack (unverified) [740] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BookStackApp/BookStack

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BOOKSTACK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOOKSTACK_ENDPOINT = _val
        break
_BOOKSTACK_AVAILABLE = bool(_BOOKSTACK_ENDPOINT)
_BOOKSTACK_IMPORT_ERROR = None if _BOOKSTACK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BookStack adapter"
)


_logger = logging.getLogger("oktimas.bookstack")


def is_bookstack_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOOKSTACK_AVAILABLE


def bookstack_memory_add(text: str, namespace: str = "bookstack") -> str:
    """Store a note in the OKTIMAS memory layer under the BookStack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bookstack_memory_search(query: str, namespace: str = "bookstack", k: int = 3) -> list:
    """Search OKTIMAS memory for BookStack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bookstack_get_info() -> dict:
    """Return BookStack integration info for discovery/registry."""
    return {
        "name": "BookStack",
        "repo": "https://github.com/BookStackApp/BookStack",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOOKSTACK_AVAILABLE,
        "load_error": _BOOKSTACK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bookstack_available",
            "bookstack_memory_add",
            "bookstack_memory_search",
        ],
    }


__all__ = [
    "is_bookstack_available",
    "bookstack_memory_add",
    "bookstack_memory_search",
    "bookstack_get_info",
]

if _BOOKSTACK_AVAILABLE:
    _logger.info("BookStack adapter configured")
else:
    _logger.debug("BookStack adapter not configured")
