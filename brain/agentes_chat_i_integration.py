"""agentes-chat integration for OKTIMAS.

agentes-chat (AGPL-3.0) [41] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentes-chat/agentes-chat

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTES_CHAT_I_URL',)
_AGENTES_CHAT_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTES_CHAT_I_ENDPOINT = _val
        break
_AGENTES_CHAT_I_AVAILABLE = bool(_AGENTES_CHAT_I_ENDPOINT)
_AGENTES_CHAT_I_IMPORT_ERROR = None if _AGENTES_CHAT_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentes-chat adapter"
)


_logger = logging.getLogger("oktimas.agentes_chat_i")


def is_agentes_chat_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTES_CHAT_I_AVAILABLE


def agentes_chat_i_memory_add(text: str, namespace: str = "agentes_chat_i") -> str:
    """Store a note in the OKTIMAS memory layer under the agentes-chat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentes_chat_i_memory_search(query: str, namespace: str = "agentes_chat_i", k: int = 3) -> list:
    """Search OKTIMAS memory for agentes-chat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentes_chat_i_get_info() -> dict:
    """Return agentes-chat integration info for discovery/registry."""
    return {
        "name": "agentes-chat",
        "repo": "https://github.com/agentes-chat/agentes-chat",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _AGENTES_CHAT_I_AVAILABLE,
        "load_error": _AGENTES_CHAT_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentes_chat_i_available",
            "agentes_chat_i_memory_add",
            "agentes_chat_i_memory_search",
        ],
    }


__all__ = [
    "is_agentes_chat_i_available",
    "agentes_chat_i_memory_add",
    "agentes_chat_i_memory_search",
    "agentes_chat_i_get_info",
]

if _AGENTES_CHAT_I_AVAILABLE:
    _logger.info("agentes-chat adapter configured")
else:
    _logger.debug("agentes-chat adapter not configured")
