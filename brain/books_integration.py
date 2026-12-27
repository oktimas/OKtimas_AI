"""Frappe Books integration for OKTIMAS.

Frappe Books (unverified) [575] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/frappe/books

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BOOKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOOKS_ENDPOINT = _val
        break
_BOOKS_AVAILABLE = bool(_BOOKS_ENDPOINT)
_BOOKS_IMPORT_ERROR = None if _BOOKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Frappe Books adapter"
)


_logger = logging.getLogger("oktimas.books")


def is_books_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOOKS_AVAILABLE


def books_memory_add(text: str, namespace: str = "books") -> str:
    """Store a note in the OKTIMAS memory layer under the Frappe Books namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def books_memory_search(query: str, namespace: str = "books", k: int = 3) -> list:
    """Search OKTIMAS memory for Frappe Books notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def books_get_info() -> dict:
    """Return Frappe Books integration info for discovery/registry."""
    return {
        "name": "Frappe Books",
        "repo": "https://github.com/frappe/books",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOOKS_AVAILABLE,
        "load_error": _BOOKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_books_available",
            "books_memory_add",
            "books_memory_search",
        ],
    }


__all__ = [
    "is_books_available",
    "books_memory_add",
    "books_memory_search",
    "books_get_info",
]

if _BOOKS_AVAILABLE:
    _logger.info("Frappe Books adapter configured")
else:
    _logger.debug("Frappe Books adapter not configured")
