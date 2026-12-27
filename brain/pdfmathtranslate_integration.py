"""PDFMathTranslate integration for OKTIMAS.

PDFMathTranslate (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pdfmathtranslate/pdfmathtranslate

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PDFMATHTRANSLATE_URL',)
_PDFMATHTRANSLATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PDFMATHTRANSLATE_ENDPOINT = _val
        break
_PDFMATHTRANSLATE_AVAILABLE = bool(_PDFMATHTRANSLATE_ENDPOINT)
_PDFMATHTRANSLATE_IMPORT_ERROR = None if _PDFMATHTRANSLATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PDFMathTranslate adapter"
)


_logger = logging.getLogger("oktimas.pdfmathtranslate")


def is_pdfmathtranslate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PDFMATHTRANSLATE_AVAILABLE


def pdfmathtranslate_memory_add(text: str, namespace: str = "pdfmathtranslate") -> str:
    """Store a note in the OKTIMAS memory layer under the PDFMathTranslate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pdfmathtranslate_memory_search(query: str, namespace: str = "pdfmathtranslate", k: int = 3) -> list:
    """Search OKTIMAS memory for PDFMathTranslate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pdfmathtranslate_get_info() -> dict:
    """Return PDFMathTranslate integration info for discovery/registry."""
    return {
        "name": "PDFMathTranslate",
        "repo": "https://github.com/pdfmathtranslate/pdfmathtranslate",
        "license": "unverified",
        "kind": "adapter",
        "available": _PDFMATHTRANSLATE_AVAILABLE,
        "load_error": _PDFMATHTRANSLATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pdfmathtranslate_available",
            "pdfmathtranslate_memory_add",
            "pdfmathtranslate_memory_search",
        ],
    }


__all__ = [
    "is_pdfmathtranslate_available",
    "pdfmathtranslate_memory_add",
    "pdfmathtranslate_memory_search",
    "pdfmathtranslate_get_info",
]

if _PDFMATHTRANSLATE_AVAILABLE:
    _logger.info("PDFMathTranslate adapter configured")
else:
    _logger.debug("PDFMathTranslate adapter not configured")
