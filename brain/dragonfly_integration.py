"""dragonfly integration for OKTIMAS.

dragonfly (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dragonflydb/dragonfly

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DRAGONFLY_URL',)
_DRAGONFLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DRAGONFLY_ENDPOINT = _val
        break
_DRAGONFLY_AVAILABLE = bool(_DRAGONFLY_ENDPOINT)
_DRAGONFLY_IMPORT_ERROR = None if _DRAGONFLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dragonfly adapter"
)


_logger = logging.getLogger("oktimas.dragonfly")


def is_dragonfly_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DRAGONFLY_AVAILABLE


def dragonfly_memory_add(text: str, namespace: str = "dragonfly") -> str:
    """Store a note in the OKTIMAS memory layer under the dragonfly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dragonfly_memory_search(query: str, namespace: str = "dragonfly", k: int = 3) -> list:
    """Search OKTIMAS memory for dragonfly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dragonfly_get_info() -> dict:
    """Return dragonfly integration info for discovery/registry."""
    return {
        "name": "dragonfly",
        "repo": "https://github.com/dragonflydb/dragonfly",
        "license": "unverified",
        "kind": "adapter",
        "available": _DRAGONFLY_AVAILABLE,
        "load_error": _DRAGONFLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dragonfly_available",
            "dragonfly_memory_add",
            "dragonfly_memory_search",
        ],
    }


__all__ = [
    "is_dragonfly_available",
    "dragonfly_memory_add",
    "dragonfly_memory_search",
    "dragonfly_get_info",
]

if _DRAGONFLY_AVAILABLE:
    _logger.info("dragonfly adapter configured")
else:
    _logger.debug("dragonfly adapter not configured")
