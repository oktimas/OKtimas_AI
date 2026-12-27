"""Screenpipe integration for OKTIMAS.

Screenpipe (MIT) [B94] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/screenpipe/screenpipe

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCREENPIPE_URL',)
_SCREENPIPE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCREENPIPE_ENDPOINT = _val
        break
_SCREENPIPE_AVAILABLE = bool(_SCREENPIPE_ENDPOINT)
_SCREENPIPE_IMPORT_ERROR = None if _SCREENPIPE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Screenpipe adapter"
)


_logger = logging.getLogger("oktimas.screenpipe")


def is_screenpipe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCREENPIPE_AVAILABLE


def screenpipe_memory_add(text: str, namespace: str = "screenpipe") -> str:
    """Store a note in the OKTIMAS memory layer under the Screenpipe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def screenpipe_memory_search(query: str, namespace: str = "screenpipe", k: int = 3) -> list:
    """Search OKTIMAS memory for Screenpipe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def screenpipe_get_info() -> dict:
    """Return Screenpipe integration info for discovery/registry."""
    return {
        "name": "Screenpipe",
        "repo": "https://github.com/screenpipe/screenpipe",
        "license": "MIT",
        "kind": "adapter",
        "available": _SCREENPIPE_AVAILABLE,
        "load_error": _SCREENPIPE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_screenpipe_available",
            "screenpipe_memory_add",
            "screenpipe_memory_search",
        ],
    }


__all__ = [
    "is_screenpipe_available",
    "screenpipe_memory_add",
    "screenpipe_memory_search",
    "screenpipe_get_info",
]

if _SCREENPIPE_AVAILABLE:
    _logger.info("Screenpipe adapter configured")
else:
    _logger.debug("Screenpipe adapter not configured")
