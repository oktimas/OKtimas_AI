"""Memorix integration for OKTIMAS.

Memorix (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AVIDS2/memorix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMORIX_URL',)
_MEMORIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMORIX_ENDPOINT = _val
        break
_MEMORIX_AVAILABLE = bool(_MEMORIX_ENDPOINT)
_MEMORIX_IMPORT_ERROR = None if _MEMORIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Memorix adapter"
)


_logger = logging.getLogger("oktimas.memorix")


def is_memorix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMORIX_AVAILABLE


def memorix_memory_add(text: str, namespace: str = "memorix") -> str:
    """Store a note in the OKTIMAS memory layer under the Memorix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memorix_memory_search(query: str, namespace: str = "memorix", k: int = 3) -> list:
    """Search OKTIMAS memory for Memorix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memorix_get_info() -> dict:
    """Return Memorix integration info for discovery/registry."""
    return {
        "name": "Memorix",
        "repo": "https://github.com/AVIDS2/memorix",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMORIX_AVAILABLE,
        "load_error": _MEMORIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memorix_available",
            "memorix_memory_add",
            "memorix_memory_search",
        ],
    }


__all__ = [
    "is_memorix_available",
    "memorix_memory_add",
    "memorix_memory_search",
    "memorix_get_info",
]

if _MEMORIX_AVAILABLE:
    _logger.info("Memorix adapter configured")
else:
    _logger.debug("Memorix adapter not configured")
