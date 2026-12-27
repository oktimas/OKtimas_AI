"""book-to-skill integration for OKTIMAS.

book-to-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/virgiliojr94/book-to-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOOK_TO_SKILL_URL',)
_BOOK_TO_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOOK_TO_SKILL_ENDPOINT = _val
        break
_BOOK_TO_SKILL_AVAILABLE = bool(_BOOK_TO_SKILL_ENDPOINT)
_BOOK_TO_SKILL_IMPORT_ERROR = None if _BOOK_TO_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the book-to-skill adapter"
)


_logger = logging.getLogger("oktimas.book_to_skill")


def is_book_to_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOOK_TO_SKILL_AVAILABLE


def book_to_skill_memory_add(text: str, namespace: str = "book_to_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the book-to-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def book_to_skill_memory_search(query: str, namespace: str = "book_to_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for book-to-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def book_to_skill_get_info() -> dict:
    """Return book-to-skill integration info for discovery/registry."""
    return {
        "name": "book-to-skill",
        "repo": "https://github.com/virgiliojr94/book-to-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOOK_TO_SKILL_AVAILABLE,
        "load_error": _BOOK_TO_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_book_to_skill_available",
            "book_to_skill_memory_add",
            "book_to_skill_memory_search",
        ],
    }


__all__ = [
    "is_book_to_skill_available",
    "book_to_skill_memory_add",
    "book_to_skill_memory_search",
    "book_to_skill_get_info",
]

if _BOOK_TO_SKILL_AVAILABLE:
    _logger.info("book-to-skill adapter configured")
else:
    _logger.debug("book-to-skill adapter not configured")
