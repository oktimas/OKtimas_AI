"""GNOME/gnome-calendar integration for OKTIMAS.

GNOME/gnome-calendar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GNOME/gnome-calendar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GNOME_GNOME_CALENDAR_URL',)
_GNOME_GNOME_CALENDAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GNOME_GNOME_CALENDAR_ENDPOINT = _val
        break
_GNOME_GNOME_CALENDAR_AVAILABLE = bool(_GNOME_GNOME_CALENDAR_ENDPOINT)
_GNOME_GNOME_CALENDAR_IMPORT_ERROR = None if _GNOME_GNOME_CALENDAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GNOME/gnome-calendar adapter"
)


_logger = logging.getLogger("oktimas.gnome_gnome_calendar")


def is_gnome_gnome_calendar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GNOME_GNOME_CALENDAR_AVAILABLE


def gnome_gnome_calendar_memory_add(text: str, namespace: str = "gnome_gnome_calendar") -> str:
    """Store a note in the OKTIMAS memory layer under the GNOME/gnome-calendar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gnome_gnome_calendar_memory_search(query: str, namespace: str = "gnome_gnome_calendar", k: int = 3) -> list:
    """Search OKTIMAS memory for GNOME/gnome-calendar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gnome_gnome_calendar_get_info() -> dict:
    """Return GNOME/gnome-calendar integration info for discovery/registry."""
    return {
        "name": "GNOME/gnome-calendar",
        "repo": "https://github.com/GNOME/gnome-calendar",
        "license": "unverified",
        "kind": "adapter",
        "available": _GNOME_GNOME_CALENDAR_AVAILABLE,
        "load_error": _GNOME_GNOME_CALENDAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gnome_gnome_calendar_available",
            "gnome_gnome_calendar_memory_add",
            "gnome_gnome_calendar_memory_search",
        ],
    }


__all__ = [
    "is_gnome_gnome_calendar_available",
    "gnome_gnome_calendar_memory_add",
    "gnome_gnome_calendar_memory_search",
    "gnome_gnome_calendar_get_info",
]

if _GNOME_GNOME_CALENDAR_AVAILABLE:
    _logger.info("GNOME/gnome-calendar adapter configured")
else:
    _logger.debug("GNOME/gnome-calendar adapter not configured")
