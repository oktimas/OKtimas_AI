"""LaTeX-OCR integration for OKTIMAS.

LaTeX-OCR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lukas-blecher/LaTeX-OCR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LATEX_OCR_URL',)
_LATEX_OCR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LATEX_OCR_ENDPOINT = _val
        break
_LATEX_OCR_AVAILABLE = bool(_LATEX_OCR_ENDPOINT)
_LATEX_OCR_IMPORT_ERROR = None if _LATEX_OCR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LaTeX-OCR adapter"
)


_logger = logging.getLogger("oktimas.latex_ocr")


def is_latex_ocr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LATEX_OCR_AVAILABLE


def latex_ocr_memory_add(text: str, namespace: str = "latex_ocr") -> str:
    """Store a note in the OKTIMAS memory layer under the LaTeX-OCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def latex_ocr_memory_search(query: str, namespace: str = "latex_ocr", k: int = 3) -> list:
    """Search OKTIMAS memory for LaTeX-OCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def latex_ocr_get_info() -> dict:
    """Return LaTeX-OCR integration info for discovery/registry."""
    return {
        "name": "LaTeX-OCR",
        "repo": "https://github.com/lukas-blecher/LaTeX-OCR",
        "license": "unverified",
        "kind": "adapter",
        "available": _LATEX_OCR_AVAILABLE,
        "load_error": _LATEX_OCR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_latex_ocr_available",
            "latex_ocr_memory_add",
            "latex_ocr_memory_search",
        ],
    }


__all__ = [
    "is_latex_ocr_available",
    "latex_ocr_memory_add",
    "latex_ocr_memory_search",
    "latex_ocr_get_info",
]

if _LATEX_OCR_AVAILABLE:
    _logger.info("LaTeX-OCR adapter configured")
else:
    _logger.debug("LaTeX-OCR adapter not configured")
