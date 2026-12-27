"""EasyOCR integration for OKTIMAS.

Deep-learning OCR for 80+ languages.
https://github.com/JaidedAI/EasyOCR

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EASYOCR_AVAILABLE = False
_EASYOCR_IMPORT_ERROR = None
try:
    import easyocr  # type: ignore
    _EASYOCR_AVAILABLE = True
    _EASYOCR_IMPORT_ERROR = None
except Exception as exc:
    _EASYOCR_AVAILABLE = False
    _EASYOCR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.easyocr")
_ENV_REQUIRED = ()


def is_easyocr_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EASYOCR_AVAILABLE


def easyocr_memory_add(text: str, namespace: str = "easyocr") -> str:
    """Store a note in the OKTIMAS memory layer under the EasyOCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def easyocr_memory_search(query: str, namespace: str = "easyocr", k: int = 3) -> list:
    """Search OKTIMAS memory for EasyOCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def easyocr_get_info() -> dict:
    """Return EasyOCR integration info for discovery/registry."""
    info = {
        "name": "EasyOCR",
        "repo": "https://github.com/JaidedAI/EasyOCR",
        "license": "Apache-2.0",
        "package": "easyocr",
        "available": _EASYOCR_AVAILABLE,
        "load_error": _EASYOCR_IMPORT_ERROR,
        "capabilities": [
            "is_easyocr_available",
            "easyocr_memory_add",
            "easyocr_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_easyocr_available",
    "easyocr_memory_add",
    "easyocr_memory_search",
    "easyocr_get_info",
]

if _EASYOCR_AVAILABLE:
    _logger.info("EasyOCR integration loaded")
else:
    _logger.debug("EasyOCR not available - no-op bridge")
