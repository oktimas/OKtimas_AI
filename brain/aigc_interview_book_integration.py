"""AIGC-Interview-Book integration for OKTIMAS.

AIGC-Interview-Book (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wethinkin/aigc-interview-book

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIGC_INTERVIEW_BOOK_URL',)
_AIGC_INTERVIEW_BOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIGC_INTERVIEW_BOOK_ENDPOINT = _val
        break
_AIGC_INTERVIEW_BOOK_AVAILABLE = bool(_AIGC_INTERVIEW_BOOK_ENDPOINT)
_AIGC_INTERVIEW_BOOK_IMPORT_ERROR = None if _AIGC_INTERVIEW_BOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AIGC-Interview-Book adapter"
)


_logger = logging.getLogger("oktimas.aigc_interview_book")


def is_aigc_interview_book_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIGC_INTERVIEW_BOOK_AVAILABLE


def aigc_interview_book_memory_add(text: str, namespace: str = "aigc_interview_book") -> str:
    """Store a note in the OKTIMAS memory layer under the AIGC-Interview-Book namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aigc_interview_book_memory_search(query: str, namespace: str = "aigc_interview_book", k: int = 3) -> list:
    """Search OKTIMAS memory for AIGC-Interview-Book notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aigc_interview_book_get_info() -> dict:
    """Return AIGC-Interview-Book integration info for discovery/registry."""
    return {
        "name": "AIGC-Interview-Book",
        "repo": "https://github.com/wethinkin/aigc-interview-book",
        "license": "unverified",
        "kind": "adapter",
        "available": _AIGC_INTERVIEW_BOOK_AVAILABLE,
        "load_error": _AIGC_INTERVIEW_BOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aigc_interview_book_available",
            "aigc_interview_book_memory_add",
            "aigc_interview_book_memory_search",
        ],
    }


__all__ = [
    "is_aigc_interview_book_available",
    "aigc_interview_book_memory_add",
    "aigc_interview_book_memory_search",
    "aigc_interview_book_get_info",
]

if _AIGC_INTERVIEW_BOOK_AVAILABLE:
    _logger.info("AIGC-Interview-Book adapter configured")
else:
    _logger.debug("AIGC-Interview-Book adapter not configured")
