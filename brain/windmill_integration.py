"""Windmill integration for OKTIMAS.

Windmill (unverified) [556] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/windmill-labs/windmill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WINDMILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WINDMILL_ENDPOINT = _val
        break
_WINDMILL_AVAILABLE = bool(_WINDMILL_ENDPOINT)
_WINDMILL_IMPORT_ERROR = None if _WINDMILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Windmill adapter"
)


_logger = logging.getLogger("oktimas.windmill")


def is_windmill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WINDMILL_AVAILABLE


def windmill_memory_add(text: str, namespace: str = "windmill") -> str:
    """Store a note in the OKTIMAS memory layer under the Windmill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def windmill_memory_search(query: str, namespace: str = "windmill", k: int = 3) -> list:
    """Search OKTIMAS memory for Windmill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def windmill_get_info() -> dict:
    """Return Windmill integration info for discovery/registry."""
    return {
        "name": "Windmill",
        "repo": "https://github.com/windmill-labs/windmill",
        "license": "unverified",
        "kind": "adapter",
        "available": _WINDMILL_AVAILABLE,
        "load_error": _WINDMILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_windmill_available",
            "windmill_memory_add",
            "windmill_memory_search",
        ],
    }


__all__ = [
    "is_windmill_available",
    "windmill_memory_add",
    "windmill_memory_search",
    "windmill_get_info",
]

if _WINDMILL_AVAILABLE:
    _logger.info("Windmill adapter configured")
else:
    _logger.debug("Windmill adapter not configured")
