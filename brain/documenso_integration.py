"""Documenso integration for OKTIMAS.

Documenso (unverified) [644] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/documenso/documenso

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DOCUMENSO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCUMENSO_ENDPOINT = _val
        break
_DOCUMENSO_AVAILABLE = bool(_DOCUMENSO_ENDPOINT)
_DOCUMENSO_IMPORT_ERROR = None if _DOCUMENSO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Documenso adapter"
)


_logger = logging.getLogger("oktimas.documenso")


def is_documenso_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCUMENSO_AVAILABLE


def documenso_memory_add(text: str, namespace: str = "documenso") -> str:
    """Store a note in the OKTIMAS memory layer under the Documenso namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def documenso_memory_search(query: str, namespace: str = "documenso", k: int = 3) -> list:
    """Search OKTIMAS memory for Documenso notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def documenso_get_info() -> dict:
    """Return Documenso integration info for discovery/registry."""
    return {
        "name": "Documenso",
        "repo": "https://github.com/documenso/documenso",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCUMENSO_AVAILABLE,
        "load_error": _DOCUMENSO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_documenso_available",
            "documenso_memory_add",
            "documenso_memory_search",
        ],
    }


__all__ = [
    "is_documenso_available",
    "documenso_memory_add",
    "documenso_memory_search",
    "documenso_get_info",
]

if _DOCUMENSO_AVAILABLE:
    _logger.info("Documenso adapter configured")
else:
    _logger.debug("Documenso adapter not configured")
