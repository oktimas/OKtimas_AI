"""mit-deep-learning-book-pdf integration for OKTIMAS.

mit-deep-learning-book-pdf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/janishar/mit-deep-learning-book-pdf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MIT_DEEP_LEARNING_BOOK_PDF_URL',)
_MIT_DEEP_LEARNING_BOOK_PDF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIT_DEEP_LEARNING_BOOK_PDF_ENDPOINT = _val
        break
_MIT_DEEP_LEARNING_BOOK_PDF_AVAILABLE = bool(_MIT_DEEP_LEARNING_BOOK_PDF_ENDPOINT)
_MIT_DEEP_LEARNING_BOOK_PDF_IMPORT_ERROR = None if _MIT_DEEP_LEARNING_BOOK_PDF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mit-deep-learning-book-pdf adapter"
)


_logger = logging.getLogger("oktimas.mit_deep_learning_book_pdf")


def is_mit_deep_learning_book_pdf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIT_DEEP_LEARNING_BOOK_PDF_AVAILABLE


def mit_deep_learning_book_pdf_memory_add(text: str, namespace: str = "mit_deep_learning_book_pdf") -> str:
    """Store a note in the OKTIMAS memory layer under the mit-deep-learning-book-pdf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mit_deep_learning_book_pdf_memory_search(query: str, namespace: str = "mit_deep_learning_book_pdf", k: int = 3) -> list:
    """Search OKTIMAS memory for mit-deep-learning-book-pdf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mit_deep_learning_book_pdf_get_info() -> dict:
    """Return mit-deep-learning-book-pdf integration info for discovery/registry."""
    return {
        "name": "mit-deep-learning-book-pdf",
        "repo": "https://github.com/janishar/mit-deep-learning-book-pdf",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIT_DEEP_LEARNING_BOOK_PDF_AVAILABLE,
        "load_error": _MIT_DEEP_LEARNING_BOOK_PDF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mit_deep_learning_book_pdf_available",
            "mit_deep_learning_book_pdf_memory_add",
            "mit_deep_learning_book_pdf_memory_search",
        ],
    }


__all__ = [
    "is_mit_deep_learning_book_pdf_available",
    "mit_deep_learning_book_pdf_memory_add",
    "mit_deep_learning_book_pdf_memory_search",
    "mit_deep_learning_book_pdf_get_info",
]

if _MIT_DEEP_LEARNING_BOOK_PDF_AVAILABLE:
    _logger.info("mit-deep-learning-book-pdf adapter configured")
else:
    _logger.debug("mit-deep-learning-book-pdf adapter not configured")
