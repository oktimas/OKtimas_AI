"""Shuffle integration for OKTIMAS.

Shuffle (unverified) [441] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Shuffle/Shuffle

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SHUFFLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHUFFLE_ENDPOINT = _val
        break
_SHUFFLE_AVAILABLE = bool(_SHUFFLE_ENDPOINT)
_SHUFFLE_IMPORT_ERROR = None if _SHUFFLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Shuffle adapter"
)


_logger = logging.getLogger("oktimas.shuffle")


def is_shuffle_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHUFFLE_AVAILABLE


def shuffle_memory_add(text: str, namespace: str = "shuffle") -> str:
    """Store a note in the OKTIMAS memory layer under the Shuffle namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shuffle_memory_search(query: str, namespace: str = "shuffle", k: int = 3) -> list:
    """Search OKTIMAS memory for Shuffle notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shuffle_get_info() -> dict:
    """Return Shuffle integration info for discovery/registry."""
    return {
        "name": "Shuffle",
        "repo": "https://github.com/Shuffle/Shuffle",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHUFFLE_AVAILABLE,
        "load_error": _SHUFFLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shuffle_available",
            "shuffle_memory_add",
            "shuffle_memory_search",
        ],
    }


__all__ = [
    "is_shuffle_available",
    "shuffle_memory_add",
    "shuffle_memory_search",
    "shuffle_get_info",
]

if _SHUFFLE_AVAILABLE:
    _logger.info("Shuffle adapter configured")
else:
    _logger.debug("Shuffle adapter not configured")
