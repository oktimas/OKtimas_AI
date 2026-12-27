"""Jupyter Book integration for OKTIMAS.

Jupyter Book (BSD License) [1046] — optional Python package bridge with OKTIMAS memory.
https://github.com/jupyter-book/jupyter-book

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JUPYTER_BOOK_AVAILABLE = False
_JUPYTER_BOOK_IMPORT_ERROR = None
try:
    import jupyter_book  # type: ignore
    _JUPYTER_BOOK_AVAILABLE = True
    _JUPYTER_BOOK_IMPORT_ERROR = None
except BaseException as exc:
    _JUPYTER_BOOK_AVAILABLE = False
    _JUPYTER_BOOK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.jupyter_book")
_ENV_REQUIRED = ()


def is_jupyter_book_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JUPYTER_BOOK_AVAILABLE


def jupyter_book_memory_add(text: str, namespace: str = "jupyter_book") -> str:
    """Store a note in the OKTIMAS memory layer under the Jupyter Book namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jupyter_book_memory_search(query: str, namespace: str = "jupyter_book", k: int = 3) -> list:
    """Search OKTIMAS memory for Jupyter Book notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jupyter_book_get_info() -> dict:
    """Return Jupyter Book integration info for discovery/registry."""
    info = {
        "name": "Jupyter Book",
        "repo": "https://github.com/jupyter-book/jupyter-book",
        "license": "BSD License",
        "package": "jupyter-book",
        "available": _JUPYTER_BOOK_AVAILABLE,
        "load_error": _JUPYTER_BOOK_IMPORT_ERROR,
        "capabilities": [
            "is_jupyter_book_available",
            "jupyter_book_memory_add",
            "jupyter_book_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_jupyter_book_available",
    "jupyter_book_memory_add",
    "jupyter_book_memory_search",
    "jupyter_book_get_info",
]

if _JUPYTER_BOOK_AVAILABLE:
    _logger.info("Jupyter Book integration loaded")
else:
    _logger.debug("Jupyter Book not available - no-op bridge")
