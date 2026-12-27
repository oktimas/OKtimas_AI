"""Chandra integration for OKTIMAS.

Chandra (unverified) [115] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datalab-to/chandra

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHANDRA_URL',)
_CHANDRA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHANDRA_ENDPOINT = _val
        break
_CHANDRA_AVAILABLE = bool(_CHANDRA_ENDPOINT)
_CHANDRA_IMPORT_ERROR = None if _CHANDRA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Chandra adapter"
)


_logger = logging.getLogger("oktimas.chandra")


def is_chandra_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHANDRA_AVAILABLE


def chandra_memory_add(text: str, namespace: str = "chandra") -> str:
    """Store a note in the OKTIMAS memory layer under the Chandra namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chandra_memory_search(query: str, namespace: str = "chandra", k: int = 3) -> list:
    """Search OKTIMAS memory for Chandra notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chandra_get_info() -> dict:
    """Return Chandra integration info for discovery/registry."""
    return {
        "name": "Chandra",
        "repo": "https://github.com/datalab-to/chandra",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHANDRA_AVAILABLE,
        "load_error": _CHANDRA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chandra_available",
            "chandra_memory_add",
            "chandra_memory_search",
        ],
    }


__all__ = [
    "is_chandra_available",
    "chandra_memory_add",
    "chandra_memory_search",
    "chandra_get_info",
]

if _CHANDRA_AVAILABLE:
    _logger.info("Chandra adapter configured")
else:
    _logger.debug("Chandra adapter not configured")
