"""opendataloader-pdf integration for OKTIMAS.

opendataloader-pdf (Apache-2.0) [10] — optional Python package bridge with OKTIMAS memory.
https://github.com/opendataloader-project/opendataloader-pdf

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENDATALOADER_PDF_AVAILABLE = False
_OPENDATALOADER_PDF_IMPORT_ERROR = None
try:
    import opendataloader_pdf  # type: ignore
    _OPENDATALOADER_PDF_AVAILABLE = True
    _OPENDATALOADER_PDF_IMPORT_ERROR = None
except BaseException as exc:
    _OPENDATALOADER_PDF_AVAILABLE = False
    _OPENDATALOADER_PDF_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.opendataloader_pdf")
_ENV_REQUIRED = ('OPENDATALOADER_PDF_URL',)


def is_opendataloader_pdf_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENDATALOADER_PDF_AVAILABLE


def opendataloader_pdf_memory_add(text: str, namespace: str = "opendataloader_pdf") -> str:
    """Store a note in the OKTIMAS memory layer under the opendataloader-pdf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opendataloader_pdf_memory_search(query: str, namespace: str = "opendataloader_pdf", k: int = 3) -> list:
    """Search OKTIMAS memory for opendataloader-pdf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opendataloader_pdf_get_info() -> dict:
    """Return opendataloader-pdf integration info for discovery/registry."""
    info = {
        "name": "opendataloader-pdf",
        "repo": "https://github.com/opendataloader-project/opendataloader-pdf",
        "license": "Apache-2.0",
        "package": "opendataloader-pdf",
        "available": _OPENDATALOADER_PDF_AVAILABLE,
        "load_error": _OPENDATALOADER_PDF_IMPORT_ERROR,
        "capabilities": [
            "is_opendataloader_pdf_available",
            "opendataloader_pdf_memory_add",
            "opendataloader_pdf_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_opendataloader_pdf_available",
    "opendataloader_pdf_memory_add",
    "opendataloader_pdf_memory_search",
    "opendataloader_pdf_get_info",
]

if _OPENDATALOADER_PDF_AVAILABLE:
    _logger.info("opendataloader-pdf integration loaded")
else:
    _logger.debug("opendataloader-pdf not available - no-op bridge")
