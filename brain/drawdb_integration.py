"""drawdb integration for OKTIMAS.

drawdb (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/drawdb-io/drawdb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DRAWDB_URL',)
_DRAWDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DRAWDB_ENDPOINT = _val
        break
_DRAWDB_AVAILABLE = bool(_DRAWDB_ENDPOINT)
_DRAWDB_IMPORT_ERROR = None if _DRAWDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the drawdb adapter"
)


_logger = logging.getLogger("oktimas.drawdb")


def is_drawdb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DRAWDB_AVAILABLE


def drawdb_memory_add(text: str, namespace: str = "drawdb") -> str:
    """Store a note in the OKTIMAS memory layer under the drawdb namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def drawdb_memory_search(query: str, namespace: str = "drawdb", k: int = 3) -> list:
    """Search OKTIMAS memory for drawdb notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def drawdb_get_info() -> dict:
    """Return drawdb integration info for discovery/registry."""
    return {
        "name": "drawdb",
        "repo": "https://github.com/drawdb-io/drawdb",
        "license": "unverified",
        "kind": "adapter",
        "available": _DRAWDB_AVAILABLE,
        "load_error": _DRAWDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_drawdb_available",
            "drawdb_memory_add",
            "drawdb_memory_search",
        ],
    }


__all__ = [
    "is_drawdb_available",
    "drawdb_memory_add",
    "drawdb_memory_search",
    "drawdb_get_info",
]

if _DRAWDB_AVAILABLE:
    _logger.info("drawdb adapter configured")
else:
    _logger.debug("drawdb adapter not configured")
