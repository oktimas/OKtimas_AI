"""row-bot integration for OKTIMAS.

row-bot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/siddsachar/row-bot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROW_BOT_URL',)
_ROW_BOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROW_BOT_ENDPOINT = _val
        break
_ROW_BOT_AVAILABLE = bool(_ROW_BOT_ENDPOINT)
_ROW_BOT_IMPORT_ERROR = None if _ROW_BOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the row-bot adapter"
)


_logger = logging.getLogger("oktimas.row_bot")


def is_row_bot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROW_BOT_AVAILABLE


def row_bot_memory_add(text: str, namespace: str = "row_bot") -> str:
    """Store a note in the OKTIMAS memory layer under the row-bot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def row_bot_memory_search(query: str, namespace: str = "row_bot", k: int = 3) -> list:
    """Search OKTIMAS memory for row-bot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def row_bot_get_info() -> dict:
    """Return row-bot integration info for discovery/registry."""
    return {
        "name": "row-bot",
        "repo": "https://github.com/siddsachar/row-bot",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROW_BOT_AVAILABLE,
        "load_error": _ROW_BOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_row_bot_available",
            "row_bot_memory_add",
            "row_bot_memory_search",
        ],
    }


__all__ = [
    "is_row_bot_available",
    "row_bot_memory_add",
    "row_bot_memory_search",
    "row_bot_get_info",
]

if _ROW_BOT_AVAILABLE:
    _logger.info("row-bot adapter configured")
else:
    _logger.debug("row-bot adapter not configured")
