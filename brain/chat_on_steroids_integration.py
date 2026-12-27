"""chat-on-steroids integration for OKTIMAS.

chat-on-steroids (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/totec448-spec/chat-on-steroids

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHAT_ON_STEROIDS_URL',)
_CHAT_ON_STEROIDS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHAT_ON_STEROIDS_ENDPOINT = _val
        break
_CHAT_ON_STEROIDS_AVAILABLE = bool(_CHAT_ON_STEROIDS_ENDPOINT)
_CHAT_ON_STEROIDS_IMPORT_ERROR = None if _CHAT_ON_STEROIDS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the chat-on-steroids adapter"
)


_logger = logging.getLogger("oktimas.chat_on_steroids")


def is_chat_on_steroids_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHAT_ON_STEROIDS_AVAILABLE


def chat_on_steroids_memory_add(text: str, namespace: str = "chat_on_steroids") -> str:
    """Store a note in the OKTIMAS memory layer under the chat-on-steroids namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chat_on_steroids_memory_search(query: str, namespace: str = "chat_on_steroids", k: int = 3) -> list:
    """Search OKTIMAS memory for chat-on-steroids notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chat_on_steroids_get_info() -> dict:
    """Return chat-on-steroids integration info for discovery/registry."""
    return {
        "name": "chat-on-steroids",
        "repo": "https://github.com/totec448-spec/chat-on-steroids",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHAT_ON_STEROIDS_AVAILABLE,
        "load_error": _CHAT_ON_STEROIDS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chat_on_steroids_available",
            "chat_on_steroids_memory_add",
            "chat_on_steroids_memory_search",
        ],
    }


__all__ = [
    "is_chat_on_steroids_available",
    "chat_on_steroids_memory_add",
    "chat_on_steroids_memory_search",
    "chat_on_steroids_get_info",
]

if _CHAT_ON_STEROIDS_AVAILABLE:
    _logger.info("chat-on-steroids adapter configured")
else:
    _logger.debug("chat-on-steroids adapter not configured")
