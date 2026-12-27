"""Recollect integration for OKTIMAS.

Recollect (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MikeK184/Recollect

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RECOLLECT_URL',)
_RECOLLECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RECOLLECT_ENDPOINT = _val
        break
_RECOLLECT_AVAILABLE = bool(_RECOLLECT_ENDPOINT)
_RECOLLECT_IMPORT_ERROR = None if _RECOLLECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Recollect adapter"
)


_logger = logging.getLogger("oktimas.recollect")


def is_recollect_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RECOLLECT_AVAILABLE


def recollect_memory_add(text: str, namespace: str = "recollect") -> str:
    """Store a note in the OKTIMAS memory layer under the Recollect namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def recollect_memory_search(query: str, namespace: str = "recollect", k: int = 3) -> list:
    """Search OKTIMAS memory for Recollect notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def recollect_get_info() -> dict:
    """Return Recollect integration info for discovery/registry."""
    return {
        "name": "Recollect",
        "repo": "https://github.com/MikeK184/Recollect",
        "license": "unverified",
        "kind": "adapter",
        "available": _RECOLLECT_AVAILABLE,
        "load_error": _RECOLLECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_recollect_available",
            "recollect_memory_add",
            "recollect_memory_search",
        ],
    }


__all__ = [
    "is_recollect_available",
    "recollect_memory_add",
    "recollect_memory_search",
    "recollect_get_info",
]

if _RECOLLECT_AVAILABLE:
    _logger.info("Recollect adapter configured")
else:
    _logger.debug("Recollect adapter not configured")
