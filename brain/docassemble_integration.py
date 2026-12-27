"""docassemble integration for OKTIMAS.

docassemble (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jhpyle/docassemble

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOCASSEMBLE_URL',)
_DOCASSEMBLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCASSEMBLE_ENDPOINT = _val
        break
_DOCASSEMBLE_AVAILABLE = bool(_DOCASSEMBLE_ENDPOINT)
_DOCASSEMBLE_IMPORT_ERROR = None if _DOCASSEMBLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the docassemble adapter"
)


_logger = logging.getLogger("oktimas.docassemble")


def is_docassemble_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCASSEMBLE_AVAILABLE


def docassemble_memory_add(text: str, namespace: str = "docassemble") -> str:
    """Store a note in the OKTIMAS memory layer under the docassemble namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docassemble_memory_search(query: str, namespace: str = "docassemble", k: int = 3) -> list:
    """Search OKTIMAS memory for docassemble notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docassemble_get_info() -> dict:
    """Return docassemble integration info for discovery/registry."""
    return {
        "name": "docassemble",
        "repo": "https://github.com/jhpyle/docassemble",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCASSEMBLE_AVAILABLE,
        "load_error": _DOCASSEMBLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_docassemble_available",
            "docassemble_memory_add",
            "docassemble_memory_search",
        ],
    }


__all__ = [
    "is_docassemble_available",
    "docassemble_memory_add",
    "docassemble_memory_search",
    "docassemble_get_info",
]

if _DOCASSEMBLE_AVAILABLE:
    _logger.info("docassemble adapter configured")
else:
    _logger.debug("docassemble adapter not configured")
