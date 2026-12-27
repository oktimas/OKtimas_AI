"""DocuSeal integration for OKTIMAS.

DocuSeal (unverified) [645] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/docusealco/docuseal

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DOCUSEAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCUSEAL_ENDPOINT = _val
        break
_DOCUSEAL_AVAILABLE = bool(_DOCUSEAL_ENDPOINT)
_DOCUSEAL_IMPORT_ERROR = None if _DOCUSEAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DocuSeal adapter"
)


_logger = logging.getLogger("oktimas.docuseal")


def is_docuseal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCUSEAL_AVAILABLE


def docuseal_memory_add(text: str, namespace: str = "docuseal") -> str:
    """Store a note in the OKTIMAS memory layer under the DocuSeal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docuseal_memory_search(query: str, namespace: str = "docuseal", k: int = 3) -> list:
    """Search OKTIMAS memory for DocuSeal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docuseal_get_info() -> dict:
    """Return DocuSeal integration info for discovery/registry."""
    return {
        "name": "DocuSeal",
        "repo": "https://github.com/docusealco/docuseal",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCUSEAL_AVAILABLE,
        "load_error": _DOCUSEAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_docuseal_available",
            "docuseal_memory_add",
            "docuseal_memory_search",
        ],
    }


__all__ = [
    "is_docuseal_available",
    "docuseal_memory_add",
    "docuseal_memory_search",
    "docuseal_get_info",
]

if _DOCUSEAL_AVAILABLE:
    _logger.info("DocuSeal adapter configured")
else:
    _logger.debug("DocuSeal adapter not configured")
