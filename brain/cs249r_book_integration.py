"""cs249r_book integration for OKTIMAS.

cs249r_book (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/harvard-edge/cs249r_book

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CS249R_BOOK_URL',)
_CS249R_BOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CS249R_BOOK_ENDPOINT = _val
        break
_CS249R_BOOK_AVAILABLE = bool(_CS249R_BOOK_ENDPOINT)
_CS249R_BOOK_IMPORT_ERROR = None if _CS249R_BOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cs249r_book adapter"
)


_logger = logging.getLogger("oktimas.cs249r_book")


def is_cs249r_book_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CS249R_BOOK_AVAILABLE


def cs249r_book_memory_add(text: str, namespace: str = "cs249r_book") -> str:
    """Store a note in the OKTIMAS memory layer under the cs249r_book namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cs249r_book_memory_search(query: str, namespace: str = "cs249r_book", k: int = 3) -> list:
    """Search OKTIMAS memory for cs249r_book notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cs249r_book_get_info() -> dict:
    """Return cs249r_book integration info for discovery/registry."""
    return {
        "name": "cs249r_book",
        "repo": "https://github.com/harvard-edge/cs249r_book",
        "license": "unverified",
        "kind": "adapter",
        "available": _CS249R_BOOK_AVAILABLE,
        "load_error": _CS249R_BOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cs249r_book_available",
            "cs249r_book_memory_add",
            "cs249r_book_memory_search",
        ],
    }


__all__ = [
    "is_cs249r_book_available",
    "cs249r_book_memory_add",
    "cs249r_book_memory_search",
    "cs249r_book_get_info",
]

if _CS249R_BOOK_AVAILABLE:
    _logger.info("cs249r_book adapter configured")
else:
    _logger.debug("cs249r_book adapter not configured")
