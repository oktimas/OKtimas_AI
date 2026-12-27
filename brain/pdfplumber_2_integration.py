"""jsvine/pdfplumber integration for OKTIMAS.

jsvine/pdfplumber (MIT License) [1120] — optional Python package bridge with OKTIMAS memory.
https://github.com/jsvine/pdfplumber

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PDFPLUMBER_2_AVAILABLE = False
_PDFPLUMBER_2_IMPORT_ERROR = None
try:
    import pdfplumber  # type: ignore
    _PDFPLUMBER_2_AVAILABLE = True
    _PDFPLUMBER_2_IMPORT_ERROR = None
except BaseException as exc:
    _PDFPLUMBER_2_AVAILABLE = False
    _PDFPLUMBER_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pdfplumber_2")
_ENV_REQUIRED = ()


def is_pdfplumber_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PDFPLUMBER_2_AVAILABLE


def pdfplumber_2_memory_add(text: str, namespace: str = "pdfplumber_2") -> str:
    """Store a note in the OKTIMAS memory layer under the jsvine/pdfplumber namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pdfplumber_2_memory_search(query: str, namespace: str = "pdfplumber_2", k: int = 3) -> list:
    """Search OKTIMAS memory for jsvine/pdfplumber notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pdfplumber_2_get_info() -> dict:
    """Return jsvine/pdfplumber integration info for discovery/registry."""
    info = {
        "name": "jsvine/pdfplumber",
        "repo": "https://github.com/jsvine/pdfplumber",
        "license": "MIT License",
        "package": "pdfplumber",
        "available": _PDFPLUMBER_2_AVAILABLE,
        "load_error": _PDFPLUMBER_2_IMPORT_ERROR,
        "capabilities": [
            "is_pdfplumber_2_available",
            "pdfplumber_2_memory_add",
            "pdfplumber_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pdfplumber_2_available",
    "pdfplumber_2_memory_add",
    "pdfplumber_2_memory_search",
    "pdfplumber_2_get_info",
]

if _PDFPLUMBER_2_AVAILABLE:
    _logger.info("jsvine/pdfplumber integration loaded")
else:
    _logger.debug("jsvine/pdfplumber not available - no-op bridge")
