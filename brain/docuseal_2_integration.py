"""docuseal integration for OKTIMAS.

docuseal (unverified) [1559] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/docusealco/docuseal

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DOCUSEAL_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCUSEAL_2_ENDPOINT = _val
        break
_DOCUSEAL_2_AVAILABLE = bool(_DOCUSEAL_2_ENDPOINT)
_DOCUSEAL_2_IMPORT_ERROR = None if _DOCUSEAL_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the docuseal adapter"
)


_logger = logging.getLogger("oktimas.docuseal_2")


def is_docuseal_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCUSEAL_2_AVAILABLE


def docuseal_2_memory_add(text: str, namespace: str = "docuseal_2") -> str:
    """Store a note in the OKTIMAS memory layer under the docuseal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docuseal_2_memory_search(query: str, namespace: str = "docuseal_2", k: int = 3) -> list:
    """Search OKTIMAS memory for docuseal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docuseal_2_get_info() -> dict:
    """Return docuseal integration info for discovery/registry."""
    return {
        "name": "docuseal",
        "repo": "https://github.com/docusealco/docuseal",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCUSEAL_2_AVAILABLE,
        "load_error": _DOCUSEAL_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_docuseal_2_available",
            "docuseal_2_memory_add",
            "docuseal_2_memory_search",
        ],
    }


__all__ = [
    "is_docuseal_2_available",
    "docuseal_2_memory_add",
    "docuseal_2_memory_search",
    "docuseal_2_get_info",
]

if _DOCUSEAL_2_AVAILABLE:
    _logger.info("docuseal adapter configured")
else:
    _logger.debug("docuseal adapter not configured")
