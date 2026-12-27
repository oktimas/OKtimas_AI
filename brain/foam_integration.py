"""Foam integration for OKTIMAS.

Foam (unverified) [1061] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/foambubble/foam

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FOAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOAM_ENDPOINT = _val
        break
_FOAM_AVAILABLE = bool(_FOAM_ENDPOINT)
_FOAM_IMPORT_ERROR = None if _FOAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Foam adapter"
)


_logger = logging.getLogger("oktimas.foam")


def is_foam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOAM_AVAILABLE


def foam_memory_add(text: str, namespace: str = "foam") -> str:
    """Store a note in the OKTIMAS memory layer under the Foam namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def foam_memory_search(query: str, namespace: str = "foam", k: int = 3) -> list:
    """Search OKTIMAS memory for Foam notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def foam_get_info() -> dict:
    """Return Foam integration info for discovery/registry."""
    return {
        "name": "Foam",
        "repo": "https://github.com/foambubble/foam",
        "license": "unverified",
        "kind": "adapter",
        "available": _FOAM_AVAILABLE,
        "load_error": _FOAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_foam_available",
            "foam_memory_add",
            "foam_memory_search",
        ],
    }


__all__ = [
    "is_foam_available",
    "foam_memory_add",
    "foam_memory_search",
    "foam_get_info",
]

if _FOAM_AVAILABLE:
    _logger.info("Foam adapter configured")
else:
    _logger.debug("Foam adapter not configured")
