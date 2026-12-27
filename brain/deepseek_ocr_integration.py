"""DeepSeek-OCR integration for OKTIMAS.

DeepSeek-OCR (unverified) [99] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deepseek-ai/DeepSeek-OCR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPSEEK_OCR_URL',)
_DEEPSEEK_OCR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPSEEK_OCR_ENDPOINT = _val
        break
_DEEPSEEK_OCR_AVAILABLE = bool(_DEEPSEEK_OCR_ENDPOINT)
_DEEPSEEK_OCR_IMPORT_ERROR = None if _DEEPSEEK_OCR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepSeek-OCR adapter"
)


_logger = logging.getLogger("oktimas.deepseek_ocr")


def is_deepseek_ocr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPSEEK_OCR_AVAILABLE


def deepseek_ocr_memory_add(text: str, namespace: str = "deepseek_ocr") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepSeek-OCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepseek_ocr_memory_search(query: str, namespace: str = "deepseek_ocr", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepSeek-OCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepseek_ocr_get_info() -> dict:
    """Return DeepSeek-OCR integration info for discovery/registry."""
    return {
        "name": "DeepSeek-OCR",
        "repo": "https://github.com/deepseek-ai/DeepSeek-OCR",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEPSEEK_OCR_AVAILABLE,
        "load_error": _DEEPSEEK_OCR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deepseek_ocr_available",
            "deepseek_ocr_memory_add",
            "deepseek_ocr_memory_search",
        ],
    }


__all__ = [
    "is_deepseek_ocr_available",
    "deepseek_ocr_memory_add",
    "deepseek_ocr_memory_search",
    "deepseek_ocr_get_info",
]

if _DEEPSEEK_OCR_AVAILABLE:
    _logger.info("DeepSeek-OCR adapter configured")
else:
    _logger.debug("DeepSeek-OCR adapter not configured")
