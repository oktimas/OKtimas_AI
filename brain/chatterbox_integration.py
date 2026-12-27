"""Chatterbox integration for OKTIMAS.

Chatterbox (unverified) [185] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/resemble-ai/chatterbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATTERBOX_URL',)
_CHATTERBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATTERBOX_ENDPOINT = _val
        break
_CHATTERBOX_AVAILABLE = bool(_CHATTERBOX_ENDPOINT)
_CHATTERBOX_IMPORT_ERROR = None if _CHATTERBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Chatterbox adapter"
)


_logger = logging.getLogger("oktimas.chatterbox")


def is_chatterbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATTERBOX_AVAILABLE


def chatterbox_memory_add(text: str, namespace: str = "chatterbox") -> str:
    """Store a note in the OKTIMAS memory layer under the Chatterbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatterbox_memory_search(query: str, namespace: str = "chatterbox", k: int = 3) -> list:
    """Search OKTIMAS memory for Chatterbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatterbox_get_info() -> dict:
    """Return Chatterbox integration info for discovery/registry."""
    return {
        "name": "Chatterbox",
        "repo": "https://github.com/resemble-ai/chatterbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHATTERBOX_AVAILABLE,
        "load_error": _CHATTERBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatterbox_available",
            "chatterbox_memory_add",
            "chatterbox_memory_search",
        ],
    }


__all__ = [
    "is_chatterbox_available",
    "chatterbox_memory_add",
    "chatterbox_memory_search",
    "chatterbox_get_info",
]

if _CHATTERBOX_AVAILABLE:
    _logger.info("Chatterbox adapter configured")
else:
    _logger.debug("Chatterbox adapter not configured")
