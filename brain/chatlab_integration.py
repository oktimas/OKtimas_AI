"""ChatLab integration for OKTIMAS.

ChatLab (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chatlab/chatlab

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATLAB_URL',)
_CHATLAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATLAB_ENDPOINT = _val
        break
_CHATLAB_AVAILABLE = bool(_CHATLAB_ENDPOINT)
_CHATLAB_IMPORT_ERROR = None if _CHATLAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChatLab adapter"
)


_logger = logging.getLogger("oktimas.chatlab")


def is_chatlab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATLAB_AVAILABLE


def chatlab_memory_add(text: str, namespace: str = "chatlab") -> str:
    """Store a note in the OKTIMAS memory layer under the ChatLab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatlab_memory_search(query: str, namespace: str = "chatlab", k: int = 3) -> list:
    """Search OKTIMAS memory for ChatLab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatlab_get_info() -> dict:
    """Return ChatLab integration info for discovery/registry."""
    return {
        "name": "ChatLab",
        "repo": "https://github.com/chatlab/chatlab",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHATLAB_AVAILABLE,
        "load_error": _CHATLAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatlab_available",
            "chatlab_memory_add",
            "chatlab_memory_search",
        ],
    }


__all__ = [
    "is_chatlab_available",
    "chatlab_memory_add",
    "chatlab_memory_search",
    "chatlab_get_info",
]

if _CHATLAB_AVAILABLE:
    _logger.info("ChatLab adapter configured")
else:
    _logger.debug("ChatLab adapter not configured")
