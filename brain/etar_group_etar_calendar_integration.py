"""Etar-Group/Etar-Calendar integration for OKTIMAS.

Etar-Group/Etar-Calendar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/etar-group/etar-calendar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ETAR_GROUP_ETAR_CALENDAR_URL',)
_ETAR_GROUP_ETAR_CALENDAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ETAR_GROUP_ETAR_CALENDAR_ENDPOINT = _val
        break
_ETAR_GROUP_ETAR_CALENDAR_AVAILABLE = bool(_ETAR_GROUP_ETAR_CALENDAR_ENDPOINT)
_ETAR_GROUP_ETAR_CALENDAR_IMPORT_ERROR = None if _ETAR_GROUP_ETAR_CALENDAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Etar-Group/Etar-Calendar adapter"
)


_logger = logging.getLogger("oktimas.etar_group_etar_calendar")


def is_etar_group_etar_calendar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ETAR_GROUP_ETAR_CALENDAR_AVAILABLE


def etar_group_etar_calendar_memory_add(text: str, namespace: str = "etar_group_etar_calendar") -> str:
    """Store a note in the OKTIMAS memory layer under the Etar-Group/Etar-Calendar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def etar_group_etar_calendar_memory_search(query: str, namespace: str = "etar_group_etar_calendar", k: int = 3) -> list:
    """Search OKTIMAS memory for Etar-Group/Etar-Calendar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def etar_group_etar_calendar_get_info() -> dict:
    """Return Etar-Group/Etar-Calendar integration info for discovery/registry."""
    return {
        "name": "Etar-Group/Etar-Calendar",
        "repo": "https://github.com/etar-group/etar-calendar",
        "license": "unverified",
        "kind": "adapter",
        "available": _ETAR_GROUP_ETAR_CALENDAR_AVAILABLE,
        "load_error": _ETAR_GROUP_ETAR_CALENDAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_etar_group_etar_calendar_available",
            "etar_group_etar_calendar_memory_add",
            "etar_group_etar_calendar_memory_search",
        ],
    }


__all__ = [
    "is_etar_group_etar_calendar_available",
    "etar_group_etar_calendar_memory_add",
    "etar_group_etar_calendar_memory_search",
    "etar_group_etar_calendar_get_info",
]

if _ETAR_GROUP_ETAR_CALENDAR_AVAILABLE:
    _logger.info("Etar-Group/Etar-Calendar adapter configured")
else:
    _logger.debug("Etar-Group/Etar-Calendar adapter not configured")
