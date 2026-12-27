"""Recaf integration for OKTIMAS.

Recaf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Col-E/Recaf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RECAF_URL',)
_RECAF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RECAF_ENDPOINT = _val
        break
_RECAF_AVAILABLE = bool(_RECAF_ENDPOINT)
_RECAF_IMPORT_ERROR = None if _RECAF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Recaf adapter"
)


_logger = logging.getLogger("oktimas.recaf")


def is_recaf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RECAF_AVAILABLE


def recaf_memory_add(text: str, namespace: str = "recaf") -> str:
    """Store a note in the OKTIMAS memory layer under the Recaf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def recaf_memory_search(query: str, namespace: str = "recaf", k: int = 3) -> list:
    """Search OKTIMAS memory for Recaf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def recaf_get_info() -> dict:
    """Return Recaf integration info for discovery/registry."""
    return {
        "name": "Recaf",
        "repo": "https://github.com/Col-E/Recaf",
        "license": "unverified",
        "kind": "adapter",
        "available": _RECAF_AVAILABLE,
        "load_error": _RECAF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_recaf_available",
            "recaf_memory_add",
            "recaf_memory_search",
        ],
    }


__all__ = [
    "is_recaf_available",
    "recaf_memory_add",
    "recaf_memory_search",
    "recaf_get_info",
]

if _RECAF_AVAILABLE:
    _logger.info("Recaf adapter configured")
else:
    _logger.debug("Recaf adapter not configured")
