"""OCRmyPDF integration for OKTIMAS.

OCRmyPDF (unverified) [668] — optional Python package bridge with OKTIMAS memory.
https://github.com/ocrmypdf/OCRmyPDF

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OCRMYPDF_AVAILABLE = False
_OCRMYPDF_IMPORT_ERROR = None
try:
    import ocrmypdf  # type: ignore
    _OCRMYPDF_AVAILABLE = True
    _OCRMYPDF_IMPORT_ERROR = None
except BaseException as exc:
    _OCRMYPDF_AVAILABLE = False
    _OCRMYPDF_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ocrmypdf")
_ENV_REQUIRED = ()


def is_ocrmypdf_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OCRMYPDF_AVAILABLE


def ocrmypdf_memory_add(text: str, namespace: str = "ocrmypdf") -> str:
    """Store a note in the OKTIMAS memory layer under the OCRmyPDF namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ocrmypdf_memory_search(query: str, namespace: str = "ocrmypdf", k: int = 3) -> list:
    """Search OKTIMAS memory for OCRmyPDF notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ocrmypdf_get_info() -> dict:
    """Return OCRmyPDF integration info for discovery/registry."""
    info = {
        "name": "OCRmyPDF",
        "repo": "https://github.com/ocrmypdf/OCRmyPDF",
        "license": "unverified",
        "package": "ocrmypdf",
        "available": _OCRMYPDF_AVAILABLE,
        "load_error": _OCRMYPDF_IMPORT_ERROR,
        "capabilities": [
            "is_ocrmypdf_available",
            "ocrmypdf_memory_add",
            "ocrmypdf_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ocrmypdf_available",
    "ocrmypdf_memory_add",
    "ocrmypdf_memory_search",
    "ocrmypdf_get_info",
]

if _OCRMYPDF_AVAILABLE:
    _logger.info("OCRmyPDF integration loaded")
else:
    _logger.debug("OCRmyPDF not available - no-op bridge")
