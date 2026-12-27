"""RAGChecker integration for OKTIMAS.

RAGChecker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/amazon-science/ragchecker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAGCHECKER_URL',)
_RAGCHECKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAGCHECKER_ENDPOINT = _val
        break
_RAGCHECKER_AVAILABLE = bool(_RAGCHECKER_ENDPOINT)
_RAGCHECKER_IMPORT_ERROR = None if _RAGCHECKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RAGChecker adapter"
)


_logger = logging.getLogger("oktimas.ragchecker")


def is_ragchecker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAGCHECKER_AVAILABLE


def ragchecker_memory_add(text: str, namespace: str = "ragchecker") -> str:
    """Store a note in the OKTIMAS memory layer under the RAGChecker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragchecker_memory_search(query: str, namespace: str = "ragchecker", k: int = 3) -> list:
    """Search OKTIMAS memory for RAGChecker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ragchecker_get_info() -> dict:
    """Return RAGChecker integration info for discovery/registry."""
    return {
        "name": "RAGChecker",
        "repo": "https://github.com/amazon-science/ragchecker",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAGCHECKER_AVAILABLE,
        "load_error": _RAGCHECKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ragchecker_available",
            "ragchecker_memory_add",
            "ragchecker_memory_search",
        ],
    }


__all__ = [
    "is_ragchecker_available",
    "ragchecker_memory_add",
    "ragchecker_memory_search",
    "ragchecker_get_info",
]

if _RAGCHECKER_AVAILABLE:
    _logger.info("RAGChecker adapter configured")
else:
    _logger.debug("RAGChecker adapter not configured")
