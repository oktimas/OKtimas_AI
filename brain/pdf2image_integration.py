"""pdf2image integration for OKTIMAS.

pdf2image (MIT) [669] — optional Python package bridge with OKTIMAS memory.
https://github.com/Belval/pdf2image

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PDF2IMAGE_AVAILABLE = False
_PDF2IMAGE_IMPORT_ERROR = None
try:
    import pdf2image  # type: ignore
    _PDF2IMAGE_AVAILABLE = True
    _PDF2IMAGE_IMPORT_ERROR = None
except BaseException as exc:
    _PDF2IMAGE_AVAILABLE = False
    _PDF2IMAGE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pdf2image")
_ENV_REQUIRED = ()


def is_pdf2image_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PDF2IMAGE_AVAILABLE


def pdf2image_memory_add(text: str, namespace: str = "pdf2image") -> str:
    """Store a note in the OKTIMAS memory layer under the pdf2image namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pdf2image_memory_search(query: str, namespace: str = "pdf2image", k: int = 3) -> list:
    """Search OKTIMAS memory for pdf2image notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pdf2image_get_info() -> dict:
    """Return pdf2image integration info for discovery/registry."""
    info = {
        "name": "pdf2image",
        "repo": "https://github.com/Belval/pdf2image",
        "license": "MIT",
        "package": "pdf2image",
        "available": _PDF2IMAGE_AVAILABLE,
        "load_error": _PDF2IMAGE_IMPORT_ERROR,
        "capabilities": [
            "is_pdf2image_available",
            "pdf2image_memory_add",
            "pdf2image_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pdf2image_available",
    "pdf2image_memory_add",
    "pdf2image_memory_search",
    "pdf2image_get_info",
]

if _PDF2IMAGE_AVAILABLE:
    _logger.info("pdf2image integration loaded")
else:
    _logger.debug("pdf2image not available - no-op bridge")
