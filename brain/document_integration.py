"""document integration for OKTIMAS.

document (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ranuts/document

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOCUMENT_URL',)
_DOCUMENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCUMENT_ENDPOINT = _val
        break
_DOCUMENT_AVAILABLE = bool(_DOCUMENT_ENDPOINT)
_DOCUMENT_IMPORT_ERROR = None if _DOCUMENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the document adapter"
)


_logger = logging.getLogger("oktimas.document")


def is_document_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCUMENT_AVAILABLE


def document_memory_add(text: str, namespace: str = "document") -> str:
    """Store a note in the OKTIMAS memory layer under the document namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def document_memory_search(query: str, namespace: str = "document", k: int = 3) -> list:
    """Search OKTIMAS memory for document notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def document_get_info() -> dict:
    """Return document integration info for discovery/registry."""
    return {
        "name": "document",
        "repo": "https://github.com/ranuts/document",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCUMENT_AVAILABLE,
        "load_error": _DOCUMENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_document_available",
            "document_memory_add",
            "document_memory_search",
        ],
    }


__all__ = [
    "is_document_available",
    "document_memory_add",
    "document_memory_search",
    "document_get_info",
]

if _DOCUMENT_AVAILABLE:
    _logger.info("document adapter configured")
else:
    _logger.debug("document adapter not configured")
