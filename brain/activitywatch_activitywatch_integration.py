"""ActivityWatch/activitywatch integration for OKTIMAS.

ActivityWatch/activitywatch (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/activitywatch/activitywatch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACTIVITYWATCH_ACTIVITYWATCH_URL',)
_ACTIVITYWATCH_ACTIVITYWATCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACTIVITYWATCH_ACTIVITYWATCH_ENDPOINT = _val
        break
_ACTIVITYWATCH_ACTIVITYWATCH_AVAILABLE = bool(_ACTIVITYWATCH_ACTIVITYWATCH_ENDPOINT)
_ACTIVITYWATCH_ACTIVITYWATCH_IMPORT_ERROR = None if _ACTIVITYWATCH_ACTIVITYWATCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ActivityWatch/activitywatch adapter"
)


_logger = logging.getLogger("oktimas.activitywatch_activitywatch")


def is_activitywatch_activitywatch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACTIVITYWATCH_ACTIVITYWATCH_AVAILABLE


def activitywatch_activitywatch_memory_add(text: str, namespace: str = "activitywatch_activitywatch") -> str:
    """Store a note in the OKTIMAS memory layer under the ActivityWatch/activitywatch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def activitywatch_activitywatch_memory_search(query: str, namespace: str = "activitywatch_activitywatch", k: int = 3) -> list:
    """Search OKTIMAS memory for ActivityWatch/activitywatch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def activitywatch_activitywatch_get_info() -> dict:
    """Return ActivityWatch/activitywatch integration info for discovery/registry."""
    return {
        "name": "ActivityWatch/activitywatch",
        "repo": "https://github.com/activitywatch/activitywatch",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACTIVITYWATCH_ACTIVITYWATCH_AVAILABLE,
        "load_error": _ACTIVITYWATCH_ACTIVITYWATCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_activitywatch_activitywatch_available",
            "activitywatch_activitywatch_memory_add",
            "activitywatch_activitywatch_memory_search",
        ],
    }


__all__ = [
    "is_activitywatch_activitywatch_available",
    "activitywatch_activitywatch_memory_add",
    "activitywatch_activitywatch_memory_search",
    "activitywatch_activitywatch_get_info",
]

if _ACTIVITYWATCH_ACTIVITYWATCH_AVAILABLE:
    _logger.info("ActivityWatch/activitywatch adapter configured")
else:
    _logger.debug("ActivityWatch/activitywatch adapter not configured")
