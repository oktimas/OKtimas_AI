"""jev-chat-jarvis integration for OKTIMAS.

jev-chat-jarvis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jev-chat/jev-chat-jarvis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JEV_CHAT_JARVIS_URL',)
_JEV_CHAT_JARVIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JEV_CHAT_JARVIS_ENDPOINT = _val
        break
_JEV_CHAT_JARVIS_AVAILABLE = bool(_JEV_CHAT_JARVIS_ENDPOINT)
_JEV_CHAT_JARVIS_IMPORT_ERROR = None if _JEV_CHAT_JARVIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jev-chat-jarvis adapter"
)


_logger = logging.getLogger("oktimas.jev_chat_jarvis")


def is_jev_chat_jarvis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JEV_CHAT_JARVIS_AVAILABLE


def jev_chat_jarvis_memory_add(text: str, namespace: str = "jev_chat_jarvis") -> str:
    """Store a note in the OKTIMAS memory layer under the jev-chat-jarvis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jev_chat_jarvis_memory_search(query: str, namespace: str = "jev_chat_jarvis", k: int = 3) -> list:
    """Search OKTIMAS memory for jev-chat-jarvis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jev_chat_jarvis_get_info() -> dict:
    """Return jev-chat-jarvis integration info for discovery/registry."""
    return {
        "name": "jev-chat-jarvis",
        "repo": "https://github.com/jev-chat/jev-chat-jarvis",
        "license": "unverified",
        "kind": "adapter",
        "available": _JEV_CHAT_JARVIS_AVAILABLE,
        "load_error": _JEV_CHAT_JARVIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jev_chat_jarvis_available",
            "jev_chat_jarvis_memory_add",
            "jev_chat_jarvis_memory_search",
        ],
    }


__all__ = [
    "is_jev_chat_jarvis_available",
    "jev_chat_jarvis_memory_add",
    "jev_chat_jarvis_memory_search",
    "jev_chat_jarvis_get_info",
]

if _JEV_CHAT_JARVIS_AVAILABLE:
    _logger.info("jev-chat-jarvis adapter configured")
else:
    _logger.debug("jev-chat-jarvis adapter not configured")
