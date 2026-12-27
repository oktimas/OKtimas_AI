"""Docmost integration for OKTIMAS.

Docmost (unverified) [742] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/docmost/docmost

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DOCMOST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCMOST_ENDPOINT = _val
        break
_DOCMOST_AVAILABLE = bool(_DOCMOST_ENDPOINT)
_DOCMOST_IMPORT_ERROR = None if _DOCMOST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Docmost adapter"
)


_logger = logging.getLogger("oktimas.docmost")


def is_docmost_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCMOST_AVAILABLE


def docmost_memory_add(text: str, namespace: str = "docmost") -> str:
    """Store a note in the OKTIMAS memory layer under the Docmost namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docmost_memory_search(query: str, namespace: str = "docmost", k: int = 3) -> list:
    """Search OKTIMAS memory for Docmost notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docmost_get_info() -> dict:
    """Return Docmost integration info for discovery/registry."""
    return {
        "name": "Docmost",
        "repo": "https://github.com/docmost/docmost",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCMOST_AVAILABLE,
        "load_error": _DOCMOST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_docmost_available",
            "docmost_memory_add",
            "docmost_memory_search",
        ],
    }


__all__ = [
    "is_docmost_available",
    "docmost_memory_add",
    "docmost_memory_search",
    "docmost_get_info",
]

if _DOCMOST_AVAILABLE:
    _logger.info("Docmost adapter configured")
else:
    _logger.debug("Docmost adapter not configured")
