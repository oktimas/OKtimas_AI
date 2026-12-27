"""worldmonitor integration for OKTIMAS.

worldmonitor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/koala73/worldmonitor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WORLDMONITOR_URL',)
_WORLDMONITOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WORLDMONITOR_ENDPOINT = _val
        break
_WORLDMONITOR_AVAILABLE = bool(_WORLDMONITOR_ENDPOINT)
_WORLDMONITOR_IMPORT_ERROR = None if _WORLDMONITOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the worldmonitor adapter"
)


_logger = logging.getLogger("oktimas.worldmonitor")


def is_worldmonitor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WORLDMONITOR_AVAILABLE


def worldmonitor_memory_add(text: str, namespace: str = "worldmonitor") -> str:
    """Store a note in the OKTIMAS memory layer under the worldmonitor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def worldmonitor_memory_search(query: str, namespace: str = "worldmonitor", k: int = 3) -> list:
    """Search OKTIMAS memory for worldmonitor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def worldmonitor_get_info() -> dict:
    """Return worldmonitor integration info for discovery/registry."""
    return {
        "name": "worldmonitor",
        "repo": "https://github.com/koala73/worldmonitor",
        "license": "unverified",
        "kind": "adapter",
        "available": _WORLDMONITOR_AVAILABLE,
        "load_error": _WORLDMONITOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_worldmonitor_available",
            "worldmonitor_memory_add",
            "worldmonitor_memory_search",
        ],
    }


__all__ = [
    "is_worldmonitor_available",
    "worldmonitor_memory_add",
    "worldmonitor_memory_search",
    "worldmonitor_get_info",
]

if _WORLDMONITOR_AVAILABLE:
    _logger.info("worldmonitor adapter configured")
else:
    _logger.debug("worldmonitor adapter not configured")
