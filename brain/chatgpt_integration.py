"""ChatGPT integration for OKTIMAS.

ChatGPT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lencx/ChatGPT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATGPT_URL',)
_CHATGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATGPT_ENDPOINT = _val
        break
_CHATGPT_AVAILABLE = bool(_CHATGPT_ENDPOINT)
_CHATGPT_IMPORT_ERROR = None if _CHATGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChatGPT adapter"
)


_logger = logging.getLogger("oktimas.chatgpt")


def is_chatgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATGPT_AVAILABLE


def chatgpt_memory_add(text: str, namespace: str = "chatgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the ChatGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatgpt_memory_search(query: str, namespace: str = "chatgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for ChatGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatgpt_get_info() -> dict:
    """Return ChatGPT integration info for discovery/registry."""
    return {
        "name": "ChatGPT",
        "repo": "https://github.com/lencx/ChatGPT",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHATGPT_AVAILABLE,
        "load_error": _CHATGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatgpt_available",
            "chatgpt_memory_add",
            "chatgpt_memory_search",
        ],
    }


__all__ = [
    "is_chatgpt_available",
    "chatgpt_memory_add",
    "chatgpt_memory_search",
    "chatgpt_get_info",
]

if _CHATGPT_AVAILABLE:
    _logger.info("ChatGPT adapter configured")
else:
    _logger.debug("ChatGPT adapter not configured")
