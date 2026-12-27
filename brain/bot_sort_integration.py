"""BoT-SORT integration for OKTIMAS.

BoT-SORT (unverified) [140] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NirAharon/BoT-SORT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOT_SORT_URL',)
_BOT_SORT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOT_SORT_ENDPOINT = _val
        break
_BOT_SORT_AVAILABLE = bool(_BOT_SORT_ENDPOINT)
_BOT_SORT_IMPORT_ERROR = None if _BOT_SORT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BoT-SORT adapter"
)


_logger = logging.getLogger("oktimas.bot_sort")


def is_bot_sort_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOT_SORT_AVAILABLE


def bot_sort_memory_add(text: str, namespace: str = "bot_sort") -> str:
    """Store a note in the OKTIMAS memory layer under the BoT-SORT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bot_sort_memory_search(query: str, namespace: str = "bot_sort", k: int = 3) -> list:
    """Search OKTIMAS memory for BoT-SORT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bot_sort_get_info() -> dict:
    """Return BoT-SORT integration info for discovery/registry."""
    return {
        "name": "BoT-SORT",
        "repo": "https://github.com/NirAharon/BoT-SORT",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOT_SORT_AVAILABLE,
        "load_error": _BOT_SORT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bot_sort_available",
            "bot_sort_memory_add",
            "bot_sort_memory_search",
        ],
    }


__all__ = [
    "is_bot_sort_available",
    "bot_sort_memory_add",
    "bot_sort_memory_search",
    "bot_sort_get_info",
]

if _BOT_SORT_AVAILABLE:
    _logger.info("BoT-SORT adapter configured")
else:
    _logger.debug("BoT-SORT adapter not configured")
