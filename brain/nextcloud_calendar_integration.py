"""nextcloud/calendar integration for OKTIMAS.

nextcloud/calendar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nextcloud/calendar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEXTCLOUD_CALENDAR_URL',)
_NEXTCLOUD_CALENDAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEXTCLOUD_CALENDAR_ENDPOINT = _val
        break
_NEXTCLOUD_CALENDAR_AVAILABLE = bool(_NEXTCLOUD_CALENDAR_ENDPOINT)
_NEXTCLOUD_CALENDAR_IMPORT_ERROR = None if _NEXTCLOUD_CALENDAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nextcloud/calendar adapter"
)


_logger = logging.getLogger("oktimas.nextcloud_calendar")


def is_nextcloud_calendar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEXTCLOUD_CALENDAR_AVAILABLE


def nextcloud_calendar_memory_add(text: str, namespace: str = "nextcloud_calendar") -> str:
    """Store a note in the OKTIMAS memory layer under the nextcloud/calendar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nextcloud_calendar_memory_search(query: str, namespace: str = "nextcloud_calendar", k: int = 3) -> list:
    """Search OKTIMAS memory for nextcloud/calendar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nextcloud_calendar_get_info() -> dict:
    """Return nextcloud/calendar integration info for discovery/registry."""
    return {
        "name": "nextcloud/calendar",
        "repo": "https://github.com/nextcloud/calendar",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEXTCLOUD_CALENDAR_AVAILABLE,
        "load_error": _NEXTCLOUD_CALENDAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nextcloud_calendar_available",
            "nextcloud_calendar_memory_add",
            "nextcloud_calendar_memory_search",
        ],
    }


__all__ = [
    "is_nextcloud_calendar_available",
    "nextcloud_calendar_memory_add",
    "nextcloud_calendar_memory_search",
    "nextcloud_calendar_get_info",
]

if _NEXTCLOUD_CALENDAR_AVAILABLE:
    _logger.info("nextcloud/calendar adapter configured")
else:
    _logger.debug("nextcloud/calendar adapter not configured")
