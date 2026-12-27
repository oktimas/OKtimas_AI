"""PaddleOCR integration for OKTIMAS.

Multilingual OCR detection/recognition.
https://github.com/PaddlePaddle/PaddleOCR

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PADDLEOCR_AVAILABLE = False
_PADDLEOCR_IMPORT_ERROR = None
try:
    import paddleocr  # type: ignore
    _PADDLEOCR_AVAILABLE = True
    _PADDLEOCR_IMPORT_ERROR = None
except Exception as exc:
    _PADDLEOCR_AVAILABLE = False
    _PADDLEOCR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.paddleocr")
_ENV_REQUIRED = ()


def is_paddleocr_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PADDLEOCR_AVAILABLE


def paddleocr_memory_add(text: str, namespace: str = "paddleocr") -> str:
    """Store a note in the OKTIMAS memory layer under the PaddleOCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paddleocr_memory_search(query: str, namespace: str = "paddleocr", k: int = 3) -> list:
    """Search OKTIMAS memory for PaddleOCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paddleocr_get_info() -> dict:
    """Return PaddleOCR integration info for discovery/registry."""
    info = {
        "name": "PaddleOCR",
        "repo": "https://github.com/PaddlePaddle/PaddleOCR",
        "license": "Apache-2.0",
        "package": "paddleocr",
        "available": _PADDLEOCR_AVAILABLE,
        "load_error": _PADDLEOCR_IMPORT_ERROR,
        "capabilities": [
            "is_paddleocr_available",
            "paddleocr_memory_add",
            "paddleocr_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_paddleocr_available",
    "paddleocr_memory_add",
    "paddleocr_memory_search",
    "paddleocr_get_info",
]

if _PADDLEOCR_AVAILABLE:
    _logger.info("PaddleOCR integration loaded")
else:
    _logger.debug("PaddleOCR not available - no-op bridge")
