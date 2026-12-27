"""Chatbox integration for OKTIMAS.

Chatbox (unverified) [314] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chatboxai/chatbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATBOX_URL',)
_CHATBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATBOX_ENDPOINT = _val
        break
_CHATBOX_AVAILABLE = bool(_CHATBOX_ENDPOINT)
_CHATBOX_IMPORT_ERROR = None if _CHATBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Chatbox adapter"
)


_logger = logging.getLogger("oktimas.chatbox")


def is_chatbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATBOX_AVAILABLE


def chatbox_memory_add(text: str, namespace: str = "chatbox") -> str:
    """Store a note in the OKTIMAS memory layer under the Chatbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatbox_memory_search(query: str, namespace: str = "chatbox", k: int = 3) -> list:
    """Search OKTIMAS memory for Chatbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatbox_get_info() -> dict:
    """Return Chatbox integration info for discovery/registry."""
    return {
        "name": "Chatbox",
        "repo": "https://github.com/chatboxai/chatbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHATBOX_AVAILABLE,
        "load_error": _CHATBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatbox_available",
            "chatbox_memory_add",
            "chatbox_memory_search",
        ],
    }


__all__ = [
    "is_chatbox_available",
    "chatbox_memory_add",
    "chatbox_memory_search",
    "chatbox_get_info",
]

if _CHATBOX_AVAILABLE:
    _logger.info("Chatbox adapter configured")
else:
    _logger.debug("Chatbox adapter not configured")
