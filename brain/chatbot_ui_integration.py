"""mckaywrigley/chatbot-ui integration for OKTIMAS.

mckaywrigley/chatbot-ui (MIT) [1663] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mckaywrigley/chatbot-ui

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATBOT_UI_URL',)
_CHATBOT_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATBOT_UI_ENDPOINT = _val
        break
_CHATBOT_UI_AVAILABLE = bool(_CHATBOT_UI_ENDPOINT)
_CHATBOT_UI_IMPORT_ERROR = None if _CHATBOT_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mckaywrigley/chatbot-ui adapter"
)


_logger = logging.getLogger("oktimas.chatbot_ui")


def is_chatbot_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATBOT_UI_AVAILABLE


def chatbot_ui_memory_add(text: str, namespace: str = "chatbot_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the mckaywrigley/chatbot-ui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatbot_ui_memory_search(query: str, namespace: str = "chatbot_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for mckaywrigley/chatbot-ui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatbot_ui_get_info() -> dict:
    """Return mckaywrigley/chatbot-ui integration info for discovery/registry."""
    return {
        "name": "mckaywrigley/chatbot-ui",
        "repo": "https://github.com/mckaywrigley/chatbot-ui",
        "license": "MIT",
        "kind": "adapter",
        "available": _CHATBOT_UI_AVAILABLE,
        "load_error": _CHATBOT_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatbot_ui_available",
            "chatbot_ui_memory_add",
            "chatbot_ui_memory_search",
        ],
    }


__all__ = [
    "is_chatbot_ui_available",
    "chatbot_ui_memory_add",
    "chatbot_ui_memory_search",
    "chatbot_ui_get_info",
]

if _CHATBOT_UI_AVAILABLE:
    _logger.info("mckaywrigley/chatbot-ui adapter configured")
else:
    _logger.debug("mckaywrigley/chatbot-ui adapter not configured")
