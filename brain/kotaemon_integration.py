"""Kotaemon integration for OKTIMAS.

Kotaemon (Apache-2.0) [B259] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cinnamon/kotaemon

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOTAEMON_DIR',)
_KOTAEMON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOTAEMON_ENDPOINT = _val
        break
_KOTAEMON_AVAILABLE = bool(_KOTAEMON_ENDPOINT)
_KOTAEMON_IMPORT_ERROR = None if _KOTAEMON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kotaemon adapter"
)


_logger = logging.getLogger("oktimas.kotaemon")


def is_kotaemon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOTAEMON_AVAILABLE


def kotaemon_memory_add(text: str, namespace: str = "kotaemon") -> str:
    """Store a note in the OKTIMAS memory layer under the Kotaemon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kotaemon_memory_search(query: str, namespace: str = "kotaemon", k: int = 3) -> list:
    """Search OKTIMAS memory for Kotaemon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kotaemon_get_info() -> dict:
    """Return Kotaemon integration info for discovery/registry."""
    return {
        "name": "Kotaemon",
        "repo": "https://github.com/cinnamon/kotaemon",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _KOTAEMON_AVAILABLE,
        "load_error": _KOTAEMON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kotaemon_available",
            "kotaemon_memory_add",
            "kotaemon_memory_search",
        ],
    }


__all__ = [
    "is_kotaemon_available",
    "kotaemon_memory_add",
    "kotaemon_memory_search",
    "kotaemon_get_info",
]

if _KOTAEMON_AVAILABLE:
    _logger.info("Kotaemon adapter configured")
else:
    _logger.debug("Kotaemon adapter not configured")
