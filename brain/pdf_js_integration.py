"""PDF.js integration for OKTIMAS.

PDF.js (unverified) [654] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mozilla/pdf.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PDF_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PDF_JS_ENDPOINT = _val
        break
_PDF_JS_AVAILABLE = bool(_PDF_JS_ENDPOINT)
_PDF_JS_IMPORT_ERROR = None if _PDF_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PDF.js adapter"
)


_logger = logging.getLogger("oktimas.pdf_js")


def is_pdf_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PDF_JS_AVAILABLE


def pdf_js_memory_add(text: str, namespace: str = "pdf_js") -> str:
    """Store a note in the OKTIMAS memory layer under the PDF.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pdf_js_memory_search(query: str, namespace: str = "pdf_js", k: int = 3) -> list:
    """Search OKTIMAS memory for PDF.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pdf_js_get_info() -> dict:
    """Return PDF.js integration info for discovery/registry."""
    return {
        "name": "PDF.js",
        "repo": "https://github.com/mozilla/pdf.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _PDF_JS_AVAILABLE,
        "load_error": _PDF_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pdf_js_available",
            "pdf_js_memory_add",
            "pdf_js_memory_search",
        ],
    }


__all__ = [
    "is_pdf_js_available",
    "pdf_js_memory_add",
    "pdf_js_memory_search",
    "pdf_js_get_info",
]

if _PDF_JS_AVAILABLE:
    _logger.info("PDF.js adapter configured")
else:
    _logger.debug("PDF.js adapter not configured")
