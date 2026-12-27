"""chatbot integration for OKTIMAS.

chatbot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vercel/chatbot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATBOT_URL',)
_CHATBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATBOT_ENDPOINT = _val
        break
_CHATBOT_AVAILABLE = bool(_CHATBOT_ENDPOINT)
_CHATBOT_IMPORT_ERROR = None if _CHATBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the chatbot adapter"
)


_logger = logging.getLogger("oktimas.chatbot")


def is_chatbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATBOT_AVAILABLE


def chatbot_memory_add(text: str, namespace: str = "chatbot") -> str:
    """Store a note in the OKTIMAS memory layer under the chatbot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatbot_memory_search(query: str, namespace: str = "chatbot", k: int = 3) -> list:
    """Search OKTIMAS memory for chatbot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatbot_get_info() -> dict:
    """Return chatbot integration info for discovery/registry."""
    return {
        "name": "chatbot",
        "repo": "https://github.com/vercel/chatbot",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHATBOT_AVAILABLE,
        "load_error": _CHATBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatbot_available",
            "chatbot_memory_add",
            "chatbot_memory_search",
        ],
    }


__all__ = [
    "is_chatbot_available",
    "chatbot_memory_add",
    "chatbot_memory_search",
    "chatbot_get_info",
]

if _CHATBOT_AVAILABLE:
    _logger.info("chatbot adapter configured")
else:
    _logger.debug("chatbot adapter not configured")
