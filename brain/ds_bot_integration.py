"""DS-Bot integration for OKTIMAS.

DS-Bot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fei-craft/ds-bot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DS_BOT_URL',)
_DS_BOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DS_BOT_ENDPOINT = _val
        break
_DS_BOT_AVAILABLE = bool(_DS_BOT_ENDPOINT)
_DS_BOT_IMPORT_ERROR = None if _DS_BOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DS-Bot adapter"
)


_logger = logging.getLogger("oktimas.ds_bot")


def is_ds_bot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DS_BOT_AVAILABLE


def ds_bot_memory_add(text: str, namespace: str = "ds_bot") -> str:
    """Store a note in the OKTIMAS memory layer under the DS-Bot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ds_bot_memory_search(query: str, namespace: str = "ds_bot", k: int = 3) -> list:
    """Search OKTIMAS memory for DS-Bot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ds_bot_get_info() -> dict:
    """Return DS-Bot integration info for discovery/registry."""
    return {
        "name": "DS-Bot",
        "repo": "https://github.com/fei-craft/ds-bot",
        "license": "unverified",
        "kind": "adapter",
        "available": _DS_BOT_AVAILABLE,
        "load_error": _DS_BOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ds_bot_available",
            "ds_bot_memory_add",
            "ds_bot_memory_search",
        ],
    }


__all__ = [
    "is_ds_bot_available",
    "ds_bot_memory_add",
    "ds_bot_memory_search",
    "ds_bot_get_info",
]

if _DS_BOT_AVAILABLE:
    _logger.info("DS-Bot adapter configured")
else:
    _logger.debug("DS-Bot adapter not configured")
