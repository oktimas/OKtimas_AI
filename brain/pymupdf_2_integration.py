"""pymupdf/PyMuPDF integration for OKTIMAS.

pymupdf/PyMuPDF (unverified) [1119] — optional Python package bridge with OKTIMAS memory.
https://github.com/pymupdf/PyMuPDF

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYMUPDF_2_AVAILABLE = False
_PYMUPDF_2_IMPORT_ERROR = None
try:
    import fitz  # type: ignore
    _PYMUPDF_2_AVAILABLE = True
    _PYMUPDF_2_IMPORT_ERROR = None
except BaseException as exc:
    _PYMUPDF_2_AVAILABLE = False
    _PYMUPDF_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pymupdf_2")
_ENV_REQUIRED = ()


def is_pymupdf_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYMUPDF_2_AVAILABLE


def pymupdf_2_memory_add(text: str, namespace: str = "pymupdf_2") -> str:
    """Store a note in the OKTIMAS memory layer under the pymupdf/PyMuPDF namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pymupdf_2_memory_search(query: str, namespace: str = "pymupdf_2", k: int = 3) -> list:
    """Search OKTIMAS memory for pymupdf/PyMuPDF notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pymupdf_2_get_info() -> dict:
    """Return pymupdf/PyMuPDF integration info for discovery/registry."""
    info = {
        "name": "pymupdf/PyMuPDF",
        "repo": "https://github.com/pymupdf/PyMuPDF",
        "license": "unverified",
        "package": "PyMuPDF",
        "available": _PYMUPDF_2_AVAILABLE,
        "load_error": _PYMUPDF_2_IMPORT_ERROR,
        "capabilities": [
            "is_pymupdf_2_available",
            "pymupdf_2_memory_add",
            "pymupdf_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pymupdf_2_available",
    "pymupdf_2_memory_add",
    "pymupdf_2_memory_search",
    "pymupdf_2_get_info",
]

if _PYMUPDF_2_AVAILABLE:
    _logger.info("pymupdf/PyMuPDF integration loaded")
else:
    _logger.debug("pymupdf/PyMuPDF not available - no-op bridge")
