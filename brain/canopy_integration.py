"""Canopy integration for OKTIMAS.

Canopy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pinecone-io/canopy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CANOPY_URL',)
_CANOPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CANOPY_ENDPOINT = _val
        break
_CANOPY_AVAILABLE = bool(_CANOPY_ENDPOINT)
_CANOPY_IMPORT_ERROR = None if _CANOPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Canopy adapter"
)


_logger = logging.getLogger("oktimas.canopy")


def is_canopy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CANOPY_AVAILABLE


def canopy_memory_add(text: str, namespace: str = "canopy") -> str:
    """Store a note in the OKTIMAS memory layer under the Canopy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def canopy_memory_search(query: str, namespace: str = "canopy", k: int = 3) -> list:
    """Search OKTIMAS memory for Canopy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def canopy_get_info() -> dict:
    """Return Canopy integration info for discovery/registry."""
    return {
        "name": "Canopy",
        "repo": "https://github.com/pinecone-io/canopy",
        "license": "unverified",
        "kind": "adapter",
        "available": _CANOPY_AVAILABLE,
        "load_error": _CANOPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_canopy_available",
            "canopy_memory_add",
            "canopy_memory_search",
        ],
    }


__all__ = [
    "is_canopy_available",
    "canopy_memory_add",
    "canopy_memory_search",
    "canopy_get_info",
]

if _CANOPY_AVAILABLE:
    _logger.info("Canopy adapter configured")
else:
    _logger.debug("Canopy adapter not configured")
