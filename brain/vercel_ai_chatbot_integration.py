"""Vercel AI Chatbot integration for OKTIMAS.

Vercel AI Chatbot (Apache-2.0) [B33] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vercel/ai-chatbot

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VERCEL_CHATBOT_URL',)
_VERCEL_AI_CHATBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VERCEL_AI_CHATBOT_ENDPOINT = _val
        break
_VERCEL_AI_CHATBOT_AVAILABLE = bool(_VERCEL_AI_CHATBOT_ENDPOINT)
_VERCEL_AI_CHATBOT_IMPORT_ERROR = None if _VERCEL_AI_CHATBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vercel AI Chatbot adapter"
)


_logger = logging.getLogger("oktimas.vercel_ai_chatbot")


def is_vercel_ai_chatbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VERCEL_AI_CHATBOT_AVAILABLE


def vercel_ai_chatbot_memory_add(text: str, namespace: str = "vercel_ai_chatbot") -> str:
    """Store a note in the OKTIMAS memory layer under the Vercel AI Chatbot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vercel_ai_chatbot_memory_search(query: str, namespace: str = "vercel_ai_chatbot", k: int = 3) -> list:
    """Search OKTIMAS memory for Vercel AI Chatbot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vercel_ai_chatbot_get_info() -> dict:
    """Return Vercel AI Chatbot integration info for discovery/registry."""
    return {
        "name": "Vercel AI Chatbot",
        "repo": "https://github.com/vercel/ai-chatbot",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _VERCEL_AI_CHATBOT_AVAILABLE,
        "load_error": _VERCEL_AI_CHATBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vercel_ai_chatbot_available",
            "vercel_ai_chatbot_memory_add",
            "vercel_ai_chatbot_memory_search",
        ],
    }


__all__ = [
    "is_vercel_ai_chatbot_available",
    "vercel_ai_chatbot_memory_add",
    "vercel_ai_chatbot_memory_search",
    "vercel_ai_chatbot_get_info",
]

if _VERCEL_AI_CHATBOT_AVAILABLE:
    _logger.info("Vercel AI Chatbot adapter configured")
else:
    _logger.debug("Vercel AI Chatbot adapter not configured")
