"""LangBot integration for OKTIMAS.

LangBot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langbot-app/langbot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGBOT_URL',)
_LANGBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGBOT_ENDPOINT = _val
        break
_LANGBOT_AVAILABLE = bool(_LANGBOT_ENDPOINT)
_LANGBOT_IMPORT_ERROR = None if _LANGBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LangBot adapter"
)


_logger = logging.getLogger("oktimas.langbot")


def is_langbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGBOT_AVAILABLE


def langbot_memory_add(text: str, namespace: str = "langbot") -> str:
    """Store a note in the OKTIMAS memory layer under the LangBot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langbot_memory_search(query: str, namespace: str = "langbot", k: int = 3) -> list:
    """Search OKTIMAS memory for LangBot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langbot_get_info() -> dict:
    """Return LangBot integration info for discovery/registry."""
    return {
        "name": "LangBot",
        "repo": "https://github.com/langbot-app/langbot",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANGBOT_AVAILABLE,
        "load_error": _LANGBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langbot_available",
            "langbot_memory_add",
            "langbot_memory_search",
        ],
    }


__all__ = [
    "is_langbot_available",
    "langbot_memory_add",
    "langbot_memory_search",
    "langbot_get_info",
]

if _LANGBOT_AVAILABLE:
    _logger.info("LangBot adapter configured")
else:
    _logger.debug("LangBot adapter not configured")
