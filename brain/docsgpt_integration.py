"""DocsGPT integration for OKTIMAS.

DocsGPT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/arc53/docsgpt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOCSGPT_URL',)
_DOCSGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCSGPT_ENDPOINT = _val
        break
_DOCSGPT_AVAILABLE = bool(_DOCSGPT_ENDPOINT)
_DOCSGPT_IMPORT_ERROR = None if _DOCSGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DocsGPT adapter"
)


_logger = logging.getLogger("oktimas.docsgpt")


def is_docsgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCSGPT_AVAILABLE


def docsgpt_memory_add(text: str, namespace: str = "docsgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the DocsGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docsgpt_memory_search(query: str, namespace: str = "docsgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for DocsGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docsgpt_get_info() -> dict:
    """Return DocsGPT integration info for discovery/registry."""
    return {
        "name": "DocsGPT",
        "repo": "https://github.com/arc53/docsgpt",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCSGPT_AVAILABLE,
        "load_error": _DOCSGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_docsgpt_available",
            "docsgpt_memory_add",
            "docsgpt_memory_search",
        ],
    }


__all__ = [
    "is_docsgpt_available",
    "docsgpt_memory_add",
    "docsgpt_memory_search",
    "docsgpt_get_info",
]

if _DOCSGPT_AVAILABLE:
    _logger.info("DocsGPT adapter configured")
else:
    _logger.debug("DocsGPT adapter not configured")
