"""lifelib integration for OKTIMAS.

lifelib (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lifelib-dev/lifelib

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIFELIB_URL',)
_LIFELIB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIFELIB_ENDPOINT = _val
        break
_LIFELIB_AVAILABLE = bool(_LIFELIB_ENDPOINT)
_LIFELIB_IMPORT_ERROR = None if _LIFELIB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lifelib adapter"
)


_logger = logging.getLogger("oktimas.lifelib")


def is_lifelib_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIFELIB_AVAILABLE


def lifelib_memory_add(text: str, namespace: str = "lifelib") -> str:
    """Store a note in the OKTIMAS memory layer under the lifelib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lifelib_memory_search(query: str, namespace: str = "lifelib", k: int = 3) -> list:
    """Search OKTIMAS memory for lifelib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lifelib_get_info() -> dict:
    """Return lifelib integration info for discovery/registry."""
    return {
        "name": "lifelib",
        "repo": "https://github.com/lifelib-dev/lifelib",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIFELIB_AVAILABLE,
        "load_error": _LIFELIB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lifelib_available",
            "lifelib_memory_add",
            "lifelib_memory_search",
        ],
    }


__all__ = [
    "is_lifelib_available",
    "lifelib_memory_add",
    "lifelib_memory_search",
    "lifelib_get_info",
]

if _LIFELIB_AVAILABLE:
    _logger.info("lifelib adapter configured")
else:
    _logger.debug("lifelib adapter not configured")
