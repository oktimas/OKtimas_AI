"""Calamari OCR integration for OKTIMAS.

Calamari OCR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/calamari-ocr/calamari

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CALAMARI_OCR_URL',)
_CALAMARI_OCR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CALAMARI_OCR_ENDPOINT = _val
        break
_CALAMARI_OCR_AVAILABLE = bool(_CALAMARI_OCR_ENDPOINT)
_CALAMARI_OCR_IMPORT_ERROR = None if _CALAMARI_OCR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Calamari OCR adapter"
)


_logger = logging.getLogger("oktimas.calamari_ocr")


def is_calamari_ocr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CALAMARI_OCR_AVAILABLE


def calamari_ocr_memory_add(text: str, namespace: str = "calamari_ocr") -> str:
    """Store a note in the OKTIMAS memory layer under the Calamari OCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def calamari_ocr_memory_search(query: str, namespace: str = "calamari_ocr", k: int = 3) -> list:
    """Search OKTIMAS memory for Calamari OCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def calamari_ocr_get_info() -> dict:
    """Return Calamari OCR integration info for discovery/registry."""
    return {
        "name": "Calamari OCR",
        "repo": "https://github.com/calamari-ocr/calamari",
        "license": "unverified",
        "kind": "adapter",
        "available": _CALAMARI_OCR_AVAILABLE,
        "load_error": _CALAMARI_OCR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_calamari_ocr_available",
            "calamari_ocr_memory_add",
            "calamari_ocr_memory_search",
        ],
    }


__all__ = [
    "is_calamari_ocr_available",
    "calamari_ocr_memory_add",
    "calamari_ocr_memory_search",
    "calamari_ocr_get_info",
]

if _CALAMARI_OCR_AVAILABLE:
    _logger.info("Calamari OCR adapter configured")
else:
    _logger.debug("Calamari OCR adapter not configured")
