"""pumpkin-book integration for OKTIMAS.

pumpkin-book (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/pumpkin-book

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PUMPKIN_BOOK_URL',)
_PUMPKIN_BOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PUMPKIN_BOOK_ENDPOINT = _val
        break
_PUMPKIN_BOOK_AVAILABLE = bool(_PUMPKIN_BOOK_ENDPOINT)
_PUMPKIN_BOOK_IMPORT_ERROR = None if _PUMPKIN_BOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pumpkin-book adapter"
)


_logger = logging.getLogger("oktimas.pumpkin_book")


def is_pumpkin_book_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PUMPKIN_BOOK_AVAILABLE


def pumpkin_book_memory_add(text: str, namespace: str = "pumpkin_book") -> str:
    """Store a note in the OKTIMAS memory layer under the pumpkin-book namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pumpkin_book_memory_search(query: str, namespace: str = "pumpkin_book", k: int = 3) -> list:
    """Search OKTIMAS memory for pumpkin-book notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pumpkin_book_get_info() -> dict:
    """Return pumpkin-book integration info for discovery/registry."""
    return {
        "name": "pumpkin-book",
        "repo": "https://github.com/datawhalechina/pumpkin-book",
        "license": "unverified",
        "kind": "adapter",
        "available": _PUMPKIN_BOOK_AVAILABLE,
        "load_error": _PUMPKIN_BOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pumpkin_book_available",
            "pumpkin_book_memory_add",
            "pumpkin_book_memory_search",
        ],
    }


__all__ = [
    "is_pumpkin_book_available",
    "pumpkin_book_memory_add",
    "pumpkin_book_memory_search",
    "pumpkin_book_get_info",
]

if _PUMPKIN_BOOK_AVAILABLE:
    _logger.info("pumpkin-book adapter configured")
else:
    _logger.debug("pumpkin-book adapter not configured")
