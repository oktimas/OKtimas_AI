"""olmOCR integration for OKTIMAS.

olmOCR (Apache Software License) [665] — optional Python package bridge with OKTIMAS memory.
https://github.com/allenai/olmocr

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OLMOCR_AVAILABLE = False
_OLMOCR_IMPORT_ERROR = None
try:
    import olmocr  # type: ignore
    _OLMOCR_AVAILABLE = True
    _OLMOCR_IMPORT_ERROR = None
except BaseException as exc:
    _OLMOCR_AVAILABLE = False
    _OLMOCR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.olmocr")
_ENV_REQUIRED = ()


def is_olmocr_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OLMOCR_AVAILABLE


def olmocr_memory_add(text: str, namespace: str = "olmocr") -> str:
    """Store a note in the OKTIMAS memory layer under the olmOCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def olmocr_memory_search(query: str, namespace: str = "olmocr", k: int = 3) -> list:
    """Search OKTIMAS memory for olmOCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def olmocr_get_info() -> dict:
    """Return olmOCR integration info for discovery/registry."""
    info = {
        "name": "olmOCR",
        "repo": "https://github.com/allenai/olmocr",
        "license": "Apache Software License",
        "package": "olmocr",
        "available": _OLMOCR_AVAILABLE,
        "load_error": _OLMOCR_IMPORT_ERROR,
        "capabilities": [
            "is_olmocr_available",
            "olmocr_memory_add",
            "olmocr_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_olmocr_available",
    "olmocr_memory_add",
    "olmocr_memory_search",
    "olmocr_get_info",
]

if _OLMOCR_AVAILABLE:
    _logger.info("olmOCR integration loaded")
else:
    _logger.debug("olmOCR not available - no-op bridge")
