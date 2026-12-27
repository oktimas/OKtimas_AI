"""Docusaurus integration for OKTIMAS.

Docusaurus (unverified) [750] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meta/docusaurus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DOCUSAURUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCUSAURUS_ENDPOINT = _val
        break
_DOCUSAURUS_AVAILABLE = bool(_DOCUSAURUS_ENDPOINT)
_DOCUSAURUS_IMPORT_ERROR = None if _DOCUSAURUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Docusaurus adapter"
)


_logger = logging.getLogger("oktimas.docusaurus")


def is_docusaurus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCUSAURUS_AVAILABLE


def docusaurus_memory_add(text: str, namespace: str = "docusaurus") -> str:
    """Store a note in the OKTIMAS memory layer under the Docusaurus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docusaurus_memory_search(query: str, namespace: str = "docusaurus", k: int = 3) -> list:
    """Search OKTIMAS memory for Docusaurus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docusaurus_get_info() -> dict:
    """Return Docusaurus integration info for discovery/registry."""
    return {
        "name": "Docusaurus",
        "repo": "https://github.com/meta/docusaurus",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCUSAURUS_AVAILABLE,
        "load_error": _DOCUSAURUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_docusaurus_available",
            "docusaurus_memory_add",
            "docusaurus_memory_search",
        ],
    }


__all__ = [
    "is_docusaurus_available",
    "docusaurus_memory_add",
    "docusaurus_memory_search",
    "docusaurus_get_info",
]

if _DOCUSAURUS_AVAILABLE:
    _logger.info("Docusaurus adapter configured")
else:
    _logger.debug("Docusaurus adapter not configured")
