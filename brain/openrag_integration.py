"""OpenRag integration for OKTIMAS.

OpenRag (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langflow-ai/openrag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENRAG_URL',)
_OPENRAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENRAG_ENDPOINT = _val
        break
_OPENRAG_AVAILABLE = bool(_OPENRAG_ENDPOINT)
_OPENRAG_IMPORT_ERROR = None if _OPENRAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenRag adapter"
)


_logger = logging.getLogger("oktimas.openrag")


def is_openrag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENRAG_AVAILABLE


def openrag_memory_add(text: str, namespace: str = "openrag") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenRag namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openrag_memory_search(query: str, namespace: str = "openrag", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenRag notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openrag_get_info() -> dict:
    """Return OpenRag integration info for discovery/registry."""
    return {
        "name": "OpenRag",
        "repo": "https://github.com/langflow-ai/openrag",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENRAG_AVAILABLE,
        "load_error": _OPENRAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openrag_available",
            "openrag_memory_add",
            "openrag_memory_search",
        ],
    }


__all__ = [
    "is_openrag_available",
    "openrag_memory_add",
    "openrag_memory_search",
    "openrag_get_info",
]

if _OPENRAG_AVAILABLE:
    _logger.info("OpenRag adapter configured")
else:
    _logger.debug("OpenRag adapter not configured")
