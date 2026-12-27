"""timeoff-management/timeoff-management integration for OKTIMAS.

timeoff-management/timeoff-management (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/timeoff-management/timeoff-management

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_URL',)
_TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_ENDPOINT = _val
        break
_TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_AVAILABLE = bool(_TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_ENDPOINT)
_TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_IMPORT_ERROR = None if _TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the timeoff-management/timeoff-management adapter"
)


_logger = logging.getLogger("oktimas.timeoff_management_timeoff_management")


def is_timeoff_management_timeoff_management_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_AVAILABLE


def timeoff_management_timeoff_management_memory_add(text: str, namespace: str = "timeoff_management_timeoff_management") -> str:
    """Store a note in the OKTIMAS memory layer under the timeoff-management/timeoff-management namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def timeoff_management_timeoff_management_memory_search(query: str, namespace: str = "timeoff_management_timeoff_management", k: int = 3) -> list:
    """Search OKTIMAS memory for timeoff-management/timeoff-management notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def timeoff_management_timeoff_management_get_info() -> dict:
    """Return timeoff-management/timeoff-management integration info for discovery/registry."""
    return {
        "name": "timeoff-management/timeoff-management",
        "repo": "https://github.com/timeoff-management/timeoff-management",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_AVAILABLE,
        "load_error": _TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_timeoff_management_timeoff_management_available",
            "timeoff_management_timeoff_management_memory_add",
            "timeoff_management_timeoff_management_memory_search",
        ],
    }


__all__ = [
    "is_timeoff_management_timeoff_management_available",
    "timeoff_management_timeoff_management_memory_add",
    "timeoff_management_timeoff_management_memory_search",
    "timeoff_management_timeoff_management_get_info",
]

if _TIMEOFF_MANAGEMENT_TIMEOFF_MANAGEMENT_AVAILABLE:
    _logger.info("timeoff-management/timeoff-management adapter configured")
else:
    _logger.debug("timeoff-management/timeoff-management adapter not configured")
