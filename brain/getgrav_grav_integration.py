"""getgrav/grav integration for OKTIMAS.

getgrav/grav (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getgrav/grav

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GETGRAV_GRAV_URL',)
_GETGRAV_GRAV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GETGRAV_GRAV_ENDPOINT = _val
        break
_GETGRAV_GRAV_AVAILABLE = bool(_GETGRAV_GRAV_ENDPOINT)
_GETGRAV_GRAV_IMPORT_ERROR = None if _GETGRAV_GRAV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the getgrav/grav adapter"
)


_logger = logging.getLogger("oktimas.getgrav_grav")


def is_getgrav_grav_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GETGRAV_GRAV_AVAILABLE


def getgrav_grav_memory_add(text: str, namespace: str = "getgrav_grav") -> str:
    """Store a note in the OKTIMAS memory layer under the getgrav/grav namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def getgrav_grav_memory_search(query: str, namespace: str = "getgrav_grav", k: int = 3) -> list:
    """Search OKTIMAS memory for getgrav/grav notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def getgrav_grav_get_info() -> dict:
    """Return getgrav/grav integration info for discovery/registry."""
    return {
        "name": "getgrav/grav",
        "repo": "https://github.com/getgrav/grav",
        "license": "unverified",
        "kind": "adapter",
        "available": _GETGRAV_GRAV_AVAILABLE,
        "load_error": _GETGRAV_GRAV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_getgrav_grav_available",
            "getgrav_grav_memory_add",
            "getgrav_grav_memory_search",
        ],
    }


__all__ = [
    "is_getgrav_grav_available",
    "getgrav_grav_memory_add",
    "getgrav_grav_memory_search",
    "getgrav_grav_get_info",
]

if _GETGRAV_GRAV_AVAILABLE:
    _logger.info("getgrav/grav adapter configured")
else:
    _logger.debug("getgrav/grav adapter not configured")
