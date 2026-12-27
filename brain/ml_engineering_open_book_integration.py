"""ML Engineering Open Book integration for OKTIMAS.

ML Engineering Open Book (unverified) [637] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stas00/ml-engineering

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ML_ENGINEERING_OPEN_BOOK_URL',)
_ML_ENGINEERING_OPEN_BOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ML_ENGINEERING_OPEN_BOOK_ENDPOINT = _val
        break
_ML_ENGINEERING_OPEN_BOOK_AVAILABLE = bool(_ML_ENGINEERING_OPEN_BOOK_ENDPOINT)
_ML_ENGINEERING_OPEN_BOOK_IMPORT_ERROR = None if _ML_ENGINEERING_OPEN_BOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ML Engineering Open Book adapter"
)


_logger = logging.getLogger("oktimas.ml_engineering_open_book")


def is_ml_engineering_open_book_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ML_ENGINEERING_OPEN_BOOK_AVAILABLE


def ml_engineering_open_book_memory_add(text: str, namespace: str = "ml_engineering_open_book") -> str:
    """Store a note in the OKTIMAS memory layer under the ML Engineering Open Book namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ml_engineering_open_book_memory_search(query: str, namespace: str = "ml_engineering_open_book", k: int = 3) -> list:
    """Search OKTIMAS memory for ML Engineering Open Book notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ml_engineering_open_book_get_info() -> dict:
    """Return ML Engineering Open Book integration info for discovery/registry."""
    return {
        "name": "ML Engineering Open Book",
        "repo": "https://github.com/stas00/ml-engineering",
        "license": "unverified",
        "kind": "adapter",
        "available": _ML_ENGINEERING_OPEN_BOOK_AVAILABLE,
        "load_error": _ML_ENGINEERING_OPEN_BOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ml_engineering_open_book_available",
            "ml_engineering_open_book_memory_add",
            "ml_engineering_open_book_memory_search",
        ],
    }


__all__ = [
    "is_ml_engineering_open_book_available",
    "ml_engineering_open_book_memory_add",
    "ml_engineering_open_book_memory_search",
    "ml_engineering_open_book_get_info",
]

if _ML_ENGINEERING_OPEN_BOOK_AVAILABLE:
    _logger.info("ML Engineering Open Book adapter configured")
else:
    _logger.debug("ML Engineering Open Book adapter not configured")
