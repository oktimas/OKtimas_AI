"""Byaldi integration for OKTIMAS.

Byaldi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/answerdotai/byaldi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BYALDI_URL',)
_BYALDI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BYALDI_ENDPOINT = _val
        break
_BYALDI_AVAILABLE = bool(_BYALDI_ENDPOINT)
_BYALDI_IMPORT_ERROR = None if _BYALDI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Byaldi adapter"
)


_logger = logging.getLogger("oktimas.byaldi")


def is_byaldi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BYALDI_AVAILABLE


def byaldi_memory_add(text: str, namespace: str = "byaldi") -> str:
    """Store a note in the OKTIMAS memory layer under the Byaldi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def byaldi_memory_search(query: str, namespace: str = "byaldi", k: int = 3) -> list:
    """Search OKTIMAS memory for Byaldi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def byaldi_get_info() -> dict:
    """Return Byaldi integration info for discovery/registry."""
    return {
        "name": "Byaldi",
        "repo": "https://github.com/answerdotai/byaldi",
        "license": "unverified",
        "kind": "adapter",
        "available": _BYALDI_AVAILABLE,
        "load_error": _BYALDI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_byaldi_available",
            "byaldi_memory_add",
            "byaldi_memory_search",
        ],
    }


__all__ = [
    "is_byaldi_available",
    "byaldi_memory_add",
    "byaldi_memory_search",
    "byaldi_get_info",
]

if _BYALDI_AVAILABLE:
    _logger.info("Byaldi adapter configured")
else:
    _logger.debug("Byaldi adapter not configured")
