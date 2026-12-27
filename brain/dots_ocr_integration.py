"""dots.ocr integration for OKTIMAS.

dots.ocr (unverified) [112] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/studio-dots-ai/dots.ocr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOTS_OCR_URL',)
_DOTS_OCR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOTS_OCR_ENDPOINT = _val
        break
_DOTS_OCR_AVAILABLE = bool(_DOTS_OCR_ENDPOINT)
_DOTS_OCR_IMPORT_ERROR = None if _DOTS_OCR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dots.ocr adapter"
)


_logger = logging.getLogger("oktimas.dots_ocr")


def is_dots_ocr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOTS_OCR_AVAILABLE


def dots_ocr_memory_add(text: str, namespace: str = "dots_ocr") -> str:
    """Store a note in the OKTIMAS memory layer under the dots.ocr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dots_ocr_memory_search(query: str, namespace: str = "dots_ocr", k: int = 3) -> list:
    """Search OKTIMAS memory for dots.ocr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dots_ocr_get_info() -> dict:
    """Return dots.ocr integration info for discovery/registry."""
    return {
        "name": "dots.ocr",
        "repo": "https://github.com/studio-dots-ai/dots.ocr",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOTS_OCR_AVAILABLE,
        "load_error": _DOTS_OCR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dots_ocr_available",
            "dots_ocr_memory_add",
            "dots_ocr_memory_search",
        ],
    }


__all__ = [
    "is_dots_ocr_available",
    "dots_ocr_memory_add",
    "dots_ocr_memory_search",
    "dots_ocr_get_info",
]

if _DOTS_OCR_AVAILABLE:
    _logger.info("dots.ocr adapter configured")
else:
    _logger.debug("dots.ocr adapter not configured")
