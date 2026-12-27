"""Convex-AI-Chat integration for OKTIMAS.

Convex-AI-Chat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/convex/convex-ai-chat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONVEX_AI_CHAT_URL',)
_CONVEX_AI_CHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONVEX_AI_CHAT_ENDPOINT = _val
        break
_CONVEX_AI_CHAT_AVAILABLE = bool(_CONVEX_AI_CHAT_ENDPOINT)
_CONVEX_AI_CHAT_IMPORT_ERROR = None if _CONVEX_AI_CHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Convex-AI-Chat adapter"
)


_logger = logging.getLogger("oktimas.convex_ai_chat")


def is_convex_ai_chat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONVEX_AI_CHAT_AVAILABLE


def convex_ai_chat_memory_add(text: str, namespace: str = "convex_ai_chat") -> str:
    """Store a note in the OKTIMAS memory layer under the Convex-AI-Chat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def convex_ai_chat_memory_search(query: str, namespace: str = "convex_ai_chat", k: int = 3) -> list:
    """Search OKTIMAS memory for Convex-AI-Chat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def convex_ai_chat_get_info() -> dict:
    """Return Convex-AI-Chat integration info for discovery/registry."""
    return {
        "name": "Convex-AI-Chat",
        "repo": "https://github.com/convex/convex-ai-chat",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONVEX_AI_CHAT_AVAILABLE,
        "load_error": _CONVEX_AI_CHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_convex_ai_chat_available",
            "convex_ai_chat_memory_add",
            "convex_ai_chat_memory_search",
        ],
    }


__all__ = [
    "is_convex_ai_chat_available",
    "convex_ai_chat_memory_add",
    "convex_ai_chat_memory_search",
    "convex_ai_chat_get_info",
]

if _CONVEX_AI_CHAT_AVAILABLE:
    _logger.info("Convex-AI-Chat adapter configured")
else:
    _logger.debug("Convex-AI-Chat adapter not configured")
