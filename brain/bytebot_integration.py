"""Bytebot integration for OKTIMAS.

Bytebot (unverified) [13] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bytebot-ai/bytebot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BYTEBOT_URL',)
_BYTEBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BYTEBOT_ENDPOINT = _val
        break
_BYTEBOT_AVAILABLE = bool(_BYTEBOT_ENDPOINT)
_BYTEBOT_IMPORT_ERROR = None if _BYTEBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bytebot adapter"
)


_logger = logging.getLogger("oktimas.bytebot")


def is_bytebot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BYTEBOT_AVAILABLE


def bytebot_memory_add(text: str, namespace: str = "bytebot") -> str:
    """Store a note in the OKTIMAS memory layer under the Bytebot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bytebot_memory_search(query: str, namespace: str = "bytebot", k: int = 3) -> list:
    """Search OKTIMAS memory for Bytebot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bytebot_get_info() -> dict:
    """Return Bytebot integration info for discovery/registry."""
    return {
        "name": "Bytebot",
        "repo": "https://github.com/bytebot-ai/bytebot",
        "license": "unverified",
        "kind": "adapter",
        "available": _BYTEBOT_AVAILABLE,
        "load_error": _BYTEBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bytebot_available",
            "bytebot_memory_add",
            "bytebot_memory_search",
        ],
    }


__all__ = [
    "is_bytebot_available",
    "bytebot_memory_add",
    "bytebot_memory_search",
    "bytebot_get_info",
]

if _BYTEBOT_AVAILABLE:
    _logger.info("Bytebot adapter configured")
else:
    _logger.debug("Bytebot adapter not configured")
