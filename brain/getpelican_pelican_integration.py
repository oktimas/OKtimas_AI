"""getpelican/pelican integration for OKTIMAS.

getpelican/pelican (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getpelican/pelican

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GETPELICAN_PELICAN_URL',)
_GETPELICAN_PELICAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GETPELICAN_PELICAN_ENDPOINT = _val
        break
_GETPELICAN_PELICAN_AVAILABLE = bool(_GETPELICAN_PELICAN_ENDPOINT)
_GETPELICAN_PELICAN_IMPORT_ERROR = None if _GETPELICAN_PELICAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the getpelican/pelican adapter"
)


_logger = logging.getLogger("oktimas.getpelican_pelican")


def is_getpelican_pelican_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GETPELICAN_PELICAN_AVAILABLE


def getpelican_pelican_memory_add(text: str, namespace: str = "getpelican_pelican") -> str:
    """Store a note in the OKTIMAS memory layer under the getpelican/pelican namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def getpelican_pelican_memory_search(query: str, namespace: str = "getpelican_pelican", k: int = 3) -> list:
    """Search OKTIMAS memory for getpelican/pelican notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def getpelican_pelican_get_info() -> dict:
    """Return getpelican/pelican integration info for discovery/registry."""
    return {
        "name": "getpelican/pelican",
        "repo": "https://github.com/getpelican/pelican",
        "license": "unverified",
        "kind": "adapter",
        "available": _GETPELICAN_PELICAN_AVAILABLE,
        "load_error": _GETPELICAN_PELICAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_getpelican_pelican_available",
            "getpelican_pelican_memory_add",
            "getpelican_pelican_memory_search",
        ],
    }


__all__ = [
    "is_getpelican_pelican_available",
    "getpelican_pelican_memory_add",
    "getpelican_pelican_memory_search",
    "getpelican_pelican_get_info",
]

if _GETPELICAN_PELICAN_AVAILABLE:
    _logger.info("getpelican/pelican adapter configured")
else:
    _logger.debug("getpelican/pelican adapter not configured")
