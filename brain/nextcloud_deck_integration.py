"""nextcloud/deck integration for OKTIMAS.

nextcloud/deck (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nextcloud/deck

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEXTCLOUD_DECK_URL',)
_NEXTCLOUD_DECK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEXTCLOUD_DECK_ENDPOINT = _val
        break
_NEXTCLOUD_DECK_AVAILABLE = bool(_NEXTCLOUD_DECK_ENDPOINT)
_NEXTCLOUD_DECK_IMPORT_ERROR = None if _NEXTCLOUD_DECK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nextcloud/deck adapter"
)


_logger = logging.getLogger("oktimas.nextcloud_deck")


def is_nextcloud_deck_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEXTCLOUD_DECK_AVAILABLE


def nextcloud_deck_memory_add(text: str, namespace: str = "nextcloud_deck") -> str:
    """Store a note in the OKTIMAS memory layer under the nextcloud/deck namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nextcloud_deck_memory_search(query: str, namespace: str = "nextcloud_deck", k: int = 3) -> list:
    """Search OKTIMAS memory for nextcloud/deck notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nextcloud_deck_get_info() -> dict:
    """Return nextcloud/deck integration info for discovery/registry."""
    return {
        "name": "nextcloud/deck",
        "repo": "https://github.com/nextcloud/deck",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEXTCLOUD_DECK_AVAILABLE,
        "load_error": _NEXTCLOUD_DECK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nextcloud_deck_available",
            "nextcloud_deck_memory_add",
            "nextcloud_deck_memory_search",
        ],
    }


__all__ = [
    "is_nextcloud_deck_available",
    "nextcloud_deck_memory_add",
    "nextcloud_deck_memory_search",
    "nextcloud_deck_get_info",
]

if _NEXTCLOUD_DECK_AVAILABLE:
    _logger.info("nextcloud/deck adapter configured")
else:
    _logger.debug("nextcloud/deck adapter not configured")
