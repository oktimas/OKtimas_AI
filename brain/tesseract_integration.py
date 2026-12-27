"""Tesseract integration for OKTIMAS.

OCR engine wrapper; needs the native tesseract binary.
https://github.com/tesseract-ocr/tesseract

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TESSERACT_AVAILABLE = False
_TESSERACT_IMPORT_ERROR = None
try:
    import pytesseract  # type: ignore
    _TESSERACT_AVAILABLE = True
    _TESSERACT_IMPORT_ERROR = None
except Exception as exc:
    _TESSERACT_AVAILABLE = False
    _TESSERACT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tesseract")
_ENV_REQUIRED = ('TESSERACT_BIN',)


def is_tesseract_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TESSERACT_AVAILABLE


def tesseract_memory_add(text: str, namespace: str = "tesseract") -> str:
    """Store a note in the OKTIMAS memory layer under the Tesseract namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tesseract_memory_search(query: str, namespace: str = "tesseract", k: int = 3) -> list:
    """Search OKTIMAS memory for Tesseract notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tesseract_get_info() -> dict:
    """Return Tesseract integration info for discovery/registry."""
    info = {
        "name": "Tesseract",
        "repo": "https://github.com/tesseract-ocr/tesseract",
        "license": "Apache-2.0",
        "package": "pytesseract",
        "available": _TESSERACT_AVAILABLE,
        "load_error": _TESSERACT_IMPORT_ERROR,
        "capabilities": [
            "is_tesseract_available",
            "tesseract_memory_add",
            "tesseract_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tesseract_available",
    "tesseract_memory_add",
    "tesseract_memory_search",
    "tesseract_get_info",
]

if _TESSERACT_AVAILABLE:
    _logger.info("Tesseract integration loaded")
else:
    _logger.debug("Tesseract not available - no-op bridge")
