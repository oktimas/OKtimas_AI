"""Rocket.Chat integration for OKTIMAS.

Rocket.Chat (unverified) [690] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RocketChat/Rocket.Chat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ROCKET_CHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROCKET_CHAT_ENDPOINT = _val
        break
_ROCKET_CHAT_AVAILABLE = bool(_ROCKET_CHAT_ENDPOINT)
_ROCKET_CHAT_IMPORT_ERROR = None if _ROCKET_CHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rocket.Chat adapter"
)


_logger = logging.getLogger("oktimas.rocket_chat")


def is_rocket_chat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROCKET_CHAT_AVAILABLE


def rocket_chat_memory_add(text: str, namespace: str = "rocket_chat") -> str:
    """Store a note in the OKTIMAS memory layer under the Rocket.Chat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rocket_chat_memory_search(query: str, namespace: str = "rocket_chat", k: int = 3) -> list:
    """Search OKTIMAS memory for Rocket.Chat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rocket_chat_get_info() -> dict:
    """Return Rocket.Chat integration info for discovery/registry."""
    return {
        "name": "Rocket.Chat",
        "repo": "https://github.com/RocketChat/Rocket.Chat",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROCKET_CHAT_AVAILABLE,
        "load_error": _ROCKET_CHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rocket_chat_available",
            "rocket_chat_memory_add",
            "rocket_chat_memory_search",
        ],
    }


__all__ = [
    "is_rocket_chat_available",
    "rocket_chat_memory_add",
    "rocket_chat_memory_search",
    "rocket_chat_get_info",
]

if _ROCKET_CHAT_AVAILABLE:
    _logger.info("Rocket.Chat adapter configured")
else:
    _logger.debug("Rocket.Chat adapter not configured")
