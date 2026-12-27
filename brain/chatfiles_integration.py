"""ChatFiles integration for OKTIMAS.

ChatFiles (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/guangzhengli/ChatFiles

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATFILES_URL',)
_CHATFILES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATFILES_ENDPOINT = _val
        break
_CHATFILES_AVAILABLE = bool(_CHATFILES_ENDPOINT)
_CHATFILES_IMPORT_ERROR = None if _CHATFILES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChatFiles adapter"
)


_logger = logging.getLogger("oktimas.chatfiles")


def is_chatfiles_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATFILES_AVAILABLE


def chatfiles_memory_add(text: str, namespace: str = "chatfiles") -> str:
    """Store a note in the OKTIMAS memory layer under the ChatFiles namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatfiles_memory_search(query: str, namespace: str = "chatfiles", k: int = 3) -> list:
    """Search OKTIMAS memory for ChatFiles notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatfiles_get_info() -> dict:
    """Return ChatFiles integration info for discovery/registry."""
    return {
        "name": "ChatFiles",
        "repo": "https://github.com/guangzhengli/ChatFiles",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHATFILES_AVAILABLE,
        "load_error": _CHATFILES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatfiles_available",
            "chatfiles_memory_add",
            "chatfiles_memory_search",
        ],
    }


__all__ = [
    "is_chatfiles_available",
    "chatfiles_memory_add",
    "chatfiles_memory_search",
    "chatfiles_get_info",
]

if _CHATFILES_AVAILABLE:
    _logger.info("ChatFiles adapter configured")
else:
    _logger.debug("ChatFiles adapter not configured")
