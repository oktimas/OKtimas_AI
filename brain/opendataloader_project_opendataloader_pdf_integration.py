"""opendataloader-pdf integration for OKTIMAS.

opendataloader-pdf (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opendataloader-project/opendataloader-pdf

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_URL',)
_OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_ENDPOINT = _val
        break
_OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_AVAILABLE = bool(_OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_ENDPOINT)
_OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_IMPORT_ERROR = None if _OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opendataloader-pdf adapter"
)


_logger = logging.getLogger("oktimas.opendataloader_project_opendataloader_pdf")


def is_opendataloader_project_opendataloader_pdf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_AVAILABLE


def opendataloader_project_opendataloader_pdf_memory_add(text: str, namespace: str = "opendataloader_project_opendataloader_pdf") -> str:
    """Store a note in the OKTIMAS memory layer under the opendataloader-pdf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opendataloader_project_opendataloader_pdf_memory_search(query: str, namespace: str = "opendataloader_project_opendataloader_pdf", k: int = 3) -> list:
    """Search OKTIMAS memory for opendataloader-pdf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opendataloader_project_opendataloader_pdf_get_info() -> dict:
    """Return opendataloader-pdf integration info for discovery/registry."""
    return {
        "name": "opendataloader-pdf",
        "repo": "https://github.com/opendataloader-project/opendataloader-pdf",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_AVAILABLE,
        "load_error": _OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opendataloader_project_opendataloader_pdf_available",
            "opendataloader_project_opendataloader_pdf_memory_add",
            "opendataloader_project_opendataloader_pdf_memory_search",
        ],
    }


__all__ = [
    "is_opendataloader_project_opendataloader_pdf_available",
    "opendataloader_project_opendataloader_pdf_memory_add",
    "opendataloader_project_opendataloader_pdf_memory_search",
    "opendataloader_project_opendataloader_pdf_get_info",
]

if _OPENDATALOADER_PROJECT_OPENDATALOADER_PDF_AVAILABLE:
    _logger.info("opendataloader-pdf adapter configured")
else:
    _logger.debug("opendataloader-pdf adapter not configured")
