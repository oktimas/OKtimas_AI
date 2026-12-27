"""Litestream integration for OKTIMAS.

Litestream (unverified) [453] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/benbjohnson/litestream

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LITESTREAM_URL',)
_LITESTREAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LITESTREAM_ENDPOINT = _val
        break
_LITESTREAM_AVAILABLE = bool(_LITESTREAM_ENDPOINT)
_LITESTREAM_IMPORT_ERROR = None if _LITESTREAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Litestream adapter"
)


_logger = logging.getLogger("oktimas.litestream")


def is_litestream_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LITESTREAM_AVAILABLE


def litestream_memory_add(text: str, namespace: str = "litestream") -> str:
    """Store a note in the OKTIMAS memory layer under the Litestream namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def litestream_memory_search(query: str, namespace: str = "litestream", k: int = 3) -> list:
    """Search OKTIMAS memory for Litestream notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def litestream_get_info() -> dict:
    """Return Litestream integration info for discovery/registry."""
    return {
        "name": "Litestream",
        "repo": "https://github.com/benbjohnson/litestream",
        "license": "unverified",
        "kind": "adapter",
        "available": _LITESTREAM_AVAILABLE,
        "load_error": _LITESTREAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_litestream_available",
            "litestream_memory_add",
            "litestream_memory_search",
        ],
    }


__all__ = [
    "is_litestream_available",
    "litestream_memory_add",
    "litestream_memory_search",
    "litestream_get_info",
]

if _LITESTREAM_AVAILABLE:
    _logger.info("Litestream adapter configured")
else:
    _logger.debug("Litestream adapter not configured")
