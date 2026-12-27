"""Umi-OCR integration for OKTIMAS.

Umi-OCR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hiroi-sora/Umi-OCR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UMI_OCR_URL',)
_UMI_OCR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UMI_OCR_ENDPOINT = _val
        break
_UMI_OCR_AVAILABLE = bool(_UMI_OCR_ENDPOINT)
_UMI_OCR_IMPORT_ERROR = None if _UMI_OCR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Umi-OCR adapter"
)


_logger = logging.getLogger("oktimas.umi_ocr")


def is_umi_ocr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UMI_OCR_AVAILABLE


def umi_ocr_memory_add(text: str, namespace: str = "umi_ocr") -> str:
    """Store a note in the OKTIMAS memory layer under the Umi-OCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def umi_ocr_memory_search(query: str, namespace: str = "umi_ocr", k: int = 3) -> list:
    """Search OKTIMAS memory for Umi-OCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def umi_ocr_get_info() -> dict:
    """Return Umi-OCR integration info for discovery/registry."""
    return {
        "name": "Umi-OCR",
        "repo": "https://github.com/hiroi-sora/Umi-OCR",
        "license": "unverified",
        "kind": "adapter",
        "available": _UMI_OCR_AVAILABLE,
        "load_error": _UMI_OCR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_umi_ocr_available",
            "umi_ocr_memory_add",
            "umi_ocr_memory_search",
        ],
    }


__all__ = [
    "is_umi_ocr_available",
    "umi_ocr_memory_add",
    "umi_ocr_memory_search",
    "umi_ocr_get_info",
]

if _UMI_OCR_AVAILABLE:
    _logger.info("Umi-OCR adapter configured")
else:
    _logger.debug("Umi-OCR adapter not configured")
