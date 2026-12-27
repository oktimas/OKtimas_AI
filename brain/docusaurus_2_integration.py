"""docusaurus integration for OKTIMAS.

docusaurus (unverified) [1354] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meta/docusaurus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DOCUSAURUS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCUSAURUS_2_ENDPOINT = _val
        break
_DOCUSAURUS_2_AVAILABLE = bool(_DOCUSAURUS_2_ENDPOINT)
_DOCUSAURUS_2_IMPORT_ERROR = None if _DOCUSAURUS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the docusaurus adapter"
)


_logger = logging.getLogger("oktimas.docusaurus_2")


def is_docusaurus_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCUSAURUS_2_AVAILABLE


def docusaurus_2_memory_add(text: str, namespace: str = "docusaurus_2") -> str:
    """Store a note in the OKTIMAS memory layer under the docusaurus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docusaurus_2_memory_search(query: str, namespace: str = "docusaurus_2", k: int = 3) -> list:
    """Search OKTIMAS memory for docusaurus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docusaurus_2_get_info() -> dict:
    """Return docusaurus integration info for discovery/registry."""
    return {
        "name": "docusaurus",
        "repo": "https://github.com/meta/docusaurus",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCUSAURUS_2_AVAILABLE,
        "load_error": _DOCUSAURUS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_docusaurus_2_available",
            "docusaurus_2_memory_add",
            "docusaurus_2_memory_search",
        ],
    }


__all__ = [
    "is_docusaurus_2_available",
    "docusaurus_2_memory_add",
    "docusaurus_2_memory_search",
    "docusaurus_2_get_info",
]

if _DOCUSAURUS_2_AVAILABLE:
    _logger.info("docusaurus adapter configured")
else:
    _logger.debug("docusaurus adapter not configured")
