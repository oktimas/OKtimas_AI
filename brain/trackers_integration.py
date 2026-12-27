"""Trackers integration for OKTIMAS.

Trackers (unverified) [120] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/roboflow/trackers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRACKERS_URL',)
_TRACKERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRACKERS_ENDPOINT = _val
        break
_TRACKERS_AVAILABLE = bool(_TRACKERS_ENDPOINT)
_TRACKERS_IMPORT_ERROR = None if _TRACKERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Trackers adapter"
)


_logger = logging.getLogger("oktimas.trackers")


def is_trackers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRACKERS_AVAILABLE


def trackers_memory_add(text: str, namespace: str = "trackers") -> str:
    """Store a note in the OKTIMAS memory layer under the Trackers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trackers_memory_search(query: str, namespace: str = "trackers", k: int = 3) -> list:
    """Search OKTIMAS memory for Trackers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trackers_get_info() -> dict:
    """Return Trackers integration info for discovery/registry."""
    return {
        "name": "Trackers",
        "repo": "https://github.com/roboflow/trackers",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRACKERS_AVAILABLE,
        "load_error": _TRACKERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trackers_available",
            "trackers_memory_add",
            "trackers_memory_search",
        ],
    }


__all__ = [
    "is_trackers_available",
    "trackers_memory_add",
    "trackers_memory_search",
    "trackers_get_info",
]

if _TRACKERS_AVAILABLE:
    _logger.info("Trackers adapter configured")
else:
    _logger.debug("Trackers adapter not configured")
