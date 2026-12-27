"""ChatDev integration for OKTIMAS.

ChatDev (Apache-2.0) [B4] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openbmb/chatdev

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATDEV_DIR',)
_CHATDEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATDEV_ENDPOINT = _val
        break
_CHATDEV_AVAILABLE = bool(_CHATDEV_ENDPOINT)
_CHATDEV_IMPORT_ERROR = None if _CHATDEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChatDev adapter"
)


_logger = logging.getLogger("oktimas.chatdev")


def is_chatdev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATDEV_AVAILABLE


def chatdev_memory_add(text: str, namespace: str = "chatdev") -> str:
    """Store a note in the OKTIMAS memory layer under the ChatDev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatdev_memory_search(query: str, namespace: str = "chatdev", k: int = 3) -> list:
    """Search OKTIMAS memory for ChatDev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatdev_get_info() -> dict:
    """Return ChatDev integration info for discovery/registry."""
    return {
        "name": "ChatDev",
        "repo": "https://github.com/openbmb/chatdev",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _CHATDEV_AVAILABLE,
        "load_error": _CHATDEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatdev_available",
            "chatdev_memory_add",
            "chatdev_memory_search",
        ],
    }


__all__ = [
    "is_chatdev_available",
    "chatdev_memory_add",
    "chatdev_memory_search",
    "chatdev_get_info",
]

if _CHATDEV_AVAILABLE:
    _logger.info("ChatDev adapter configured")
else:
    _logger.debug("ChatDev adapter not configured")
