"""magika integration for OKTIMAS.

magika (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/magika

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAGIKA_URL',)
_MAGIKA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAGIKA_ENDPOINT = _val
        break
_MAGIKA_AVAILABLE = bool(_MAGIKA_ENDPOINT)
_MAGIKA_IMPORT_ERROR = None if _MAGIKA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the magika adapter"
)


_logger = logging.getLogger("oktimas.magika")


def is_magika_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAGIKA_AVAILABLE


def magika_memory_add(text: str, namespace: str = "magika") -> str:
    """Store a note in the OKTIMAS memory layer under the magika namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magika_memory_search(query: str, namespace: str = "magika", k: int = 3) -> list:
    """Search OKTIMAS memory for magika notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magika_get_info() -> dict:
    """Return magika integration info for discovery/registry."""
    return {
        "name": "magika",
        "repo": "https://github.com/google/magika",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAGIKA_AVAILABLE,
        "load_error": _MAGIKA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_magika_available",
            "magika_memory_add",
            "magika_memory_search",
        ],
    }


__all__ = [
    "is_magika_available",
    "magika_memory_add",
    "magika_memory_search",
    "magika_get_info",
]

if _MAGIKA_AVAILABLE:
    _logger.info("magika adapter configured")
else:
    _logger.debug("magika adapter not configured")
