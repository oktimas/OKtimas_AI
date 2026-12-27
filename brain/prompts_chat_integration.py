"""prompts.chat integration for OKTIMAS.

prompts.chat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/f/prompts.chat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROMPTS_CHAT_URL',)
_PROMPTS_CHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMPTS_CHAT_ENDPOINT = _val
        break
_PROMPTS_CHAT_AVAILABLE = bool(_PROMPTS_CHAT_ENDPOINT)
_PROMPTS_CHAT_IMPORT_ERROR = None if _PROMPTS_CHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the prompts.chat adapter"
)


_logger = logging.getLogger("oktimas.prompts_chat")


def is_prompts_chat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMPTS_CHAT_AVAILABLE


def prompts_chat_memory_add(text: str, namespace: str = "prompts_chat") -> str:
    """Store a note in the OKTIMAS memory layer under the prompts.chat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prompts_chat_memory_search(query: str, namespace: str = "prompts_chat", k: int = 3) -> list:
    """Search OKTIMAS memory for prompts.chat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prompts_chat_get_info() -> dict:
    """Return prompts.chat integration info for discovery/registry."""
    return {
        "name": "prompts.chat",
        "repo": "https://github.com/f/prompts.chat",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROMPTS_CHAT_AVAILABLE,
        "load_error": _PROMPTS_CHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prompts_chat_available",
            "prompts_chat_memory_add",
            "prompts_chat_memory_search",
        ],
    }


__all__ = [
    "is_prompts_chat_available",
    "prompts_chat_memory_add",
    "prompts_chat_memory_search",
    "prompts_chat_get_info",
]

if _PROMPTS_CHAT_AVAILABLE:
    _logger.info("prompts.chat adapter configured")
else:
    _logger.debug("prompts.chat adapter not configured")
