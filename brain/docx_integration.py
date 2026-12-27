"""docx integration for OKTIMAS.

docx (unverified) [673] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dolanmiu/docx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DOCX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCX_ENDPOINT = _val
        break
_DOCX_AVAILABLE = bool(_DOCX_ENDPOINT)
_DOCX_IMPORT_ERROR = None if _DOCX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the docx adapter"
)


_logger = logging.getLogger("oktimas.docx")


def is_docx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCX_AVAILABLE


def docx_memory_add(text: str, namespace: str = "docx") -> str:
    """Store a note in the OKTIMAS memory layer under the docx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docx_memory_search(query: str, namespace: str = "docx", k: int = 3) -> list:
    """Search OKTIMAS memory for docx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docx_get_info() -> dict:
    """Return docx integration info for discovery/registry."""
    return {
        "name": "docx",
        "repo": "https://github.com/dolanmiu/docx",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCX_AVAILABLE,
        "load_error": _DOCX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_docx_available",
            "docx_memory_add",
            "docx_memory_search",
        ],
    }


__all__ = [
    "is_docx_available",
    "docx_memory_add",
    "docx_memory_search",
    "docx_get_info",
]

if _DOCX_AVAILABLE:
    _logger.info("docx adapter configured")
else:
    _logger.debug("docx adapter not configured")
