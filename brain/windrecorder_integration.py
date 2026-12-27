"""Windrecorder integration for OKTIMAS.

Windrecorder (unverified) [67] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yuka-friends/Windrecorder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WINDRECORDER_URL',)
_WINDRECORDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WINDRECORDER_ENDPOINT = _val
        break
_WINDRECORDER_AVAILABLE = bool(_WINDRECORDER_ENDPOINT)
_WINDRECORDER_IMPORT_ERROR = None if _WINDRECORDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Windrecorder adapter"
)


_logger = logging.getLogger("oktimas.windrecorder")


def is_windrecorder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WINDRECORDER_AVAILABLE


def windrecorder_memory_add(text: str, namespace: str = "windrecorder") -> str:
    """Store a note in the OKTIMAS memory layer under the Windrecorder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def windrecorder_memory_search(query: str, namespace: str = "windrecorder", k: int = 3) -> list:
    """Search OKTIMAS memory for Windrecorder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def windrecorder_get_info() -> dict:
    """Return Windrecorder integration info for discovery/registry."""
    return {
        "name": "Windrecorder",
        "repo": "https://github.com/yuka-friends/Windrecorder",
        "license": "unverified",
        "kind": "adapter",
        "available": _WINDRECORDER_AVAILABLE,
        "load_error": _WINDRECORDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_windrecorder_available",
            "windrecorder_memory_add",
            "windrecorder_memory_search",
        ],
    }


__all__ = [
    "is_windrecorder_available",
    "windrecorder_memory_add",
    "windrecorder_memory_search",
    "windrecorder_get_info",
]

if _WINDRECORDER_AVAILABLE:
    _logger.info("Windrecorder adapter configured")
else:
    _logger.debug("Windrecorder adapter not configured")
