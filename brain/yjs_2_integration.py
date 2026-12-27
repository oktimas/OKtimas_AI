"""Yjs integration for OKTIMAS.

Yjs (unverified) [434] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yjs/yjs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YJS_2_URL',)
_YJS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YJS_2_ENDPOINT = _val
        break
_YJS_2_AVAILABLE = bool(_YJS_2_ENDPOINT)
_YJS_2_IMPORT_ERROR = None if _YJS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Yjs adapter"
)


_logger = logging.getLogger("oktimas.yjs_2")


def is_yjs_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YJS_2_AVAILABLE


def yjs_2_memory_add(text: str, namespace: str = "yjs_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Yjs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yjs_2_memory_search(query: str, namespace: str = "yjs_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Yjs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yjs_2_get_info() -> dict:
    """Return Yjs integration info for discovery/registry."""
    return {
        "name": "Yjs",
        "repo": "https://github.com/yjs/yjs",
        "license": "unverified",
        "kind": "adapter",
        "available": _YJS_2_AVAILABLE,
        "load_error": _YJS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yjs_2_available",
            "yjs_2_memory_add",
            "yjs_2_memory_search",
        ],
    }


__all__ = [
    "is_yjs_2_available",
    "yjs_2_memory_add",
    "yjs_2_memory_search",
    "yjs_2_get_info",
]

if _YJS_2_AVAILABLE:
    _logger.info("Yjs adapter configured")
else:
    _logger.debug("Yjs adapter not configured")
