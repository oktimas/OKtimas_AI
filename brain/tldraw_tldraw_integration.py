"""tldraw integration for OKTIMAS.

tldraw (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tldraw/tldraw

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TLDRAW_TLDRAW_URL',)
_TLDRAW_TLDRAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TLDRAW_TLDRAW_ENDPOINT = _val
        break
_TLDRAW_TLDRAW_AVAILABLE = bool(_TLDRAW_TLDRAW_ENDPOINT)
_TLDRAW_TLDRAW_IMPORT_ERROR = None if _TLDRAW_TLDRAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tldraw adapter"
)


_logger = logging.getLogger("oktimas.tldraw_tldraw")


def is_tldraw_tldraw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TLDRAW_TLDRAW_AVAILABLE


def tldraw_tldraw_memory_add(text: str, namespace: str = "tldraw_tldraw") -> str:
    """Store a note in the OKTIMAS memory layer under the tldraw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tldraw_tldraw_memory_search(query: str, namespace: str = "tldraw_tldraw", k: int = 3) -> list:
    """Search OKTIMAS memory for tldraw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tldraw_tldraw_get_info() -> dict:
    """Return tldraw integration info for discovery/registry."""
    return {
        "name": "tldraw",
        "repo": "https://github.com/tldraw/tldraw",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _TLDRAW_TLDRAW_AVAILABLE,
        "load_error": _TLDRAW_TLDRAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tldraw_tldraw_available",
            "tldraw_tldraw_memory_add",
            "tldraw_tldraw_memory_search",
        ],
    }


__all__ = [
    "is_tldraw_tldraw_available",
    "tldraw_tldraw_memory_add",
    "tldraw_tldraw_memory_search",
    "tldraw_tldraw_get_info",
]

if _TLDRAW_TLDRAW_AVAILABLE:
    _logger.info("tldraw adapter configured")
else:
    _logger.debug("tldraw adapter not configured")
