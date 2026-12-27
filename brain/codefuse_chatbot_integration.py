"""codefuse chatbot integration for OKTIMAS.

codefuse chatbot (NOASSERTION) [15] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/codefuse-ai/codefuse-chatbot

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEFUSE_CHATBOT_URL',)
_CODEFUSE_CHATBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEFUSE_CHATBOT_ENDPOINT = _val
        break
_CODEFUSE_CHATBOT_AVAILABLE = bool(_CODEFUSE_CHATBOT_ENDPOINT)
_CODEFUSE_CHATBOT_IMPORT_ERROR = None if _CODEFUSE_CHATBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the codefuse chatbot adapter"
)


_logger = logging.getLogger("oktimas.codefuse_chatbot")


def is_codefuse_chatbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEFUSE_CHATBOT_AVAILABLE


def codefuse_chatbot_memory_add(text: str, namespace: str = "codefuse_chatbot") -> str:
    """Store a note in the OKTIMAS memory layer under the codefuse chatbot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codefuse_chatbot_memory_search(query: str, namespace: str = "codefuse_chatbot", k: int = 3) -> list:
    """Search OKTIMAS memory for codefuse chatbot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codefuse_chatbot_get_info() -> dict:
    """Return codefuse chatbot integration info for discovery/registry."""
    return {
        "name": "codefuse chatbot",
        "repo": "https://github.com/codefuse-ai/codefuse-chatbot",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _CODEFUSE_CHATBOT_AVAILABLE,
        "load_error": _CODEFUSE_CHATBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codefuse_chatbot_available",
            "codefuse_chatbot_memory_add",
            "codefuse_chatbot_memory_search",
        ],
    }


__all__ = [
    "is_codefuse_chatbot_available",
    "codefuse_chatbot_memory_add",
    "codefuse_chatbot_memory_search",
    "codefuse_chatbot_get_info",
]

if _CODEFUSE_CHATBOT_AVAILABLE:
    _logger.info("codefuse chatbot adapter configured")
else:
    _logger.debug("codefuse chatbot adapter not configured")
