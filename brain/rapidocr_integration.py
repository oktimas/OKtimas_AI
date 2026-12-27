"""RapidOCR integration for OKTIMAS.

RapidOCR (Apache-2.0) [49] — optional Python package bridge with OKTIMAS memory.
https://github.com/RapidAI/RapidOCR

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RAPIDOCR_AVAILABLE = False
_RAPIDOCR_IMPORT_ERROR = None
try:
    import rapidocr  # type: ignore
    _RAPIDOCR_AVAILABLE = True
    _RAPIDOCR_IMPORT_ERROR = None
except BaseException as exc:
    _RAPIDOCR_AVAILABLE = False
    _RAPIDOCR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rapidocr")
_ENV_REQUIRED = ('RAPIDOCR_URL',)


def is_rapidocr_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RAPIDOCR_AVAILABLE


def rapidocr_memory_add(text: str, namespace: str = "rapidocr") -> str:
    """Store a note in the OKTIMAS memory layer under the RapidOCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rapidocr_memory_search(query: str, namespace: str = "rapidocr", k: int = 3) -> list:
    """Search OKTIMAS memory for RapidOCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rapidocr_get_info() -> dict:
    """Return RapidOCR integration info for discovery/registry."""
    info = {
        "name": "RapidOCR",
        "repo": "https://github.com/RapidAI/RapidOCR",
        "license": "Apache-2.0",
        "package": "rapidocr",
        "available": _RAPIDOCR_AVAILABLE,
        "load_error": _RAPIDOCR_IMPORT_ERROR,
        "capabilities": [
            "is_rapidocr_available",
            "rapidocr_memory_add",
            "rapidocr_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rapidocr_available",
    "rapidocr_memory_add",
    "rapidocr_memory_search",
    "rapidocr_get_info",
]

if _RAPIDOCR_AVAILABLE:
    _logger.info("RapidOCR integration loaded")
else:
    _logger.debug("RapidOCR not available - no-op bridge")
