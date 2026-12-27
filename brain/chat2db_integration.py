"""Chat2DB integration for OKTIMAS.

Chat2DB (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/codephiliax/chat2db

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHAT2DB_URL',)
_CHAT2DB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHAT2DB_ENDPOINT = _val
        break
_CHAT2DB_AVAILABLE = bool(_CHAT2DB_ENDPOINT)
_CHAT2DB_IMPORT_ERROR = None if _CHAT2DB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Chat2DB adapter"
)


_logger = logging.getLogger("oktimas.chat2db")


def is_chat2db_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHAT2DB_AVAILABLE


def chat2db_memory_add(text: str, namespace: str = "chat2db") -> str:
    """Store a note in the OKTIMAS memory layer under the Chat2DB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chat2db_memory_search(query: str, namespace: str = "chat2db", k: int = 3) -> list:
    """Search OKTIMAS memory for Chat2DB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chat2db_get_info() -> dict:
    """Return Chat2DB integration info for discovery/registry."""
    return {
        "name": "Chat2DB",
        "repo": "https://github.com/codephiliax/chat2db",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHAT2DB_AVAILABLE,
        "load_error": _CHAT2DB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chat2db_available",
            "chat2db_memory_add",
            "chat2db_memory_search",
        ],
    }


__all__ = [
    "is_chat2db_available",
    "chat2db_memory_add",
    "chat2db_memory_search",
    "chat2db_get_info",
]

if _CHAT2DB_AVAILABLE:
    _logger.info("Chat2DB adapter configured")
else:
    _logger.debug("Chat2DB adapter not configured")
