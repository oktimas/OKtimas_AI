"""ChatGLM2-6B integration for OKTIMAS.

ChatGLM2-6B (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zai-org/ChatGLM2-6B

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATGLM2_6B_URL',)
_CHATGLM2_6B_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATGLM2_6B_ENDPOINT = _val
        break
_CHATGLM2_6B_AVAILABLE = bool(_CHATGLM2_6B_ENDPOINT)
_CHATGLM2_6B_IMPORT_ERROR = None if _CHATGLM2_6B_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChatGLM2-6B adapter"
)


_logger = logging.getLogger("oktimas.chatglm2_6b")


def is_chatglm2_6b_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATGLM2_6B_AVAILABLE


def chatglm2_6b_memory_add(text: str, namespace: str = "chatglm2_6b") -> str:
    """Store a note in the OKTIMAS memory layer under the ChatGLM2-6B namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatglm2_6b_memory_search(query: str, namespace: str = "chatglm2_6b", k: int = 3) -> list:
    """Search OKTIMAS memory for ChatGLM2-6B notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatglm2_6b_get_info() -> dict:
    """Return ChatGLM2-6B integration info for discovery/registry."""
    return {
        "name": "ChatGLM2-6B",
        "repo": "https://github.com/zai-org/ChatGLM2-6B",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHATGLM2_6B_AVAILABLE,
        "load_error": _CHATGLM2_6B_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatglm2_6b_available",
            "chatglm2_6b_memory_add",
            "chatglm2_6b_memory_search",
        ],
    }


__all__ = [
    "is_chatglm2_6b_available",
    "chatglm2_6b_memory_add",
    "chatglm2_6b_memory_search",
    "chatglm2_6b_get_info",
]

if _CHATGLM2_6B_AVAILABLE:
    _logger.info("ChatGLM2-6B adapter configured")
else:
    _logger.debug("ChatGLM2-6B adapter not configured")
