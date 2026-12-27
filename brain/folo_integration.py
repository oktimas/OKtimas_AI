"""Folo integration for OKTIMAS.

Folo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RSSNext/Folo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FOLO_URL',)
_FOLO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOLO_ENDPOINT = _val
        break
_FOLO_AVAILABLE = bool(_FOLO_ENDPOINT)
_FOLO_IMPORT_ERROR = None if _FOLO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Folo adapter"
)


_logger = logging.getLogger("oktimas.folo")


def is_folo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOLO_AVAILABLE


def folo_memory_add(text: str, namespace: str = "folo") -> str:
    """Store a note in the OKTIMAS memory layer under the Folo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def folo_memory_search(query: str, namespace: str = "folo", k: int = 3) -> list:
    """Search OKTIMAS memory for Folo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def folo_get_info() -> dict:
    """Return Folo integration info for discovery/registry."""
    return {
        "name": "Folo",
        "repo": "https://github.com/RSSNext/Folo",
        "license": "unverified",
        "kind": "adapter",
        "available": _FOLO_AVAILABLE,
        "load_error": _FOLO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_folo_available",
            "folo_memory_add",
            "folo_memory_search",
        ],
    }


__all__ = [
    "is_folo_available",
    "folo_memory_add",
    "folo_memory_search",
    "folo_get_info",
]

if _FOLO_AVAILABLE:
    _logger.info("Folo adapter configured")
else:
    _logger.debug("Folo adapter not configured")
