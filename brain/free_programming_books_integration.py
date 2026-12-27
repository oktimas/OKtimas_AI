"""free-programming-books integration for OKTIMAS.

free-programming-books (unverified) [1325] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EbookFoundation/free-programming-books

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FREE_PROGRAMMING_BOOKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREE_PROGRAMMING_BOOKS_ENDPOINT = _val
        break
_FREE_PROGRAMMING_BOOKS_AVAILABLE = bool(_FREE_PROGRAMMING_BOOKS_ENDPOINT)
_FREE_PROGRAMMING_BOOKS_IMPORT_ERROR = None if _FREE_PROGRAMMING_BOOKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the free-programming-books adapter"
)


_logger = logging.getLogger("oktimas.free_programming_books")


def is_free_programming_books_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREE_PROGRAMMING_BOOKS_AVAILABLE


def free_programming_books_memory_add(text: str, namespace: str = "free_programming_books") -> str:
    """Store a note in the OKTIMAS memory layer under the free-programming-books namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def free_programming_books_memory_search(query: str, namespace: str = "free_programming_books", k: int = 3) -> list:
    """Search OKTIMAS memory for free-programming-books notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def free_programming_books_get_info() -> dict:
    """Return free-programming-books integration info for discovery/registry."""
    return {
        "name": "free-programming-books",
        "repo": "https://github.com/EbookFoundation/free-programming-books",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREE_PROGRAMMING_BOOKS_AVAILABLE,
        "load_error": _FREE_PROGRAMMING_BOOKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_free_programming_books_available",
            "free_programming_books_memory_add",
            "free_programming_books_memory_search",
        ],
    }


__all__ = [
    "is_free_programming_books_available",
    "free_programming_books_memory_add",
    "free_programming_books_memory_search",
    "free_programming_books_get_info",
]

if _FREE_PROGRAMMING_BOOKS_AVAILABLE:
    _logger.info("free-programming-books adapter configured")
else:
    _logger.debug("free-programming-books adapter not configured")
