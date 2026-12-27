"""RAGxplorer integration for OKTIMAS.

RAGxplorer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gabrielchua/ragxplorer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAGXPLORER_URL',)
_RAGXPLORER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAGXPLORER_ENDPOINT = _val
        break
_RAGXPLORER_AVAILABLE = bool(_RAGXPLORER_ENDPOINT)
_RAGXPLORER_IMPORT_ERROR = None if _RAGXPLORER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RAGxplorer adapter"
)


_logger = logging.getLogger("oktimas.ragxplorer")


def is_ragxplorer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAGXPLORER_AVAILABLE


def ragxplorer_memory_add(text: str, namespace: str = "ragxplorer") -> str:
    """Store a note in the OKTIMAS memory layer under the RAGxplorer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragxplorer_memory_search(query: str, namespace: str = "ragxplorer", k: int = 3) -> list:
    """Search OKTIMAS memory for RAGxplorer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ragxplorer_get_info() -> dict:
    """Return RAGxplorer integration info for discovery/registry."""
    return {
        "name": "RAGxplorer",
        "repo": "https://github.com/gabrielchua/ragxplorer",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAGXPLORER_AVAILABLE,
        "load_error": _RAGXPLORER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ragxplorer_available",
            "ragxplorer_memory_add",
            "ragxplorer_memory_search",
        ],
    }


__all__ = [
    "is_ragxplorer_available",
    "ragxplorer_memory_add",
    "ragxplorer_memory_search",
    "ragxplorer_get_info",
]

if _RAGXPLORER_AVAILABLE:
    _logger.info("RAGxplorer adapter configured")
else:
    _logger.debug("RAGxplorer adapter not configured")
