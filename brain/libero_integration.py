"""LIBERO integration for OKTIMAS.

LIBERO (unverified) [529] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Lifelong-Robot-Learning/LIBERO

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBERO_URL',)
_LIBERO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBERO_ENDPOINT = _val
        break
_LIBERO_AVAILABLE = bool(_LIBERO_ENDPOINT)
_LIBERO_IMPORT_ERROR = None if _LIBERO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LIBERO adapter"
)


_logger = logging.getLogger("oktimas.libero")


def is_libero_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBERO_AVAILABLE


def libero_memory_add(text: str, namespace: str = "libero") -> str:
    """Store a note in the OKTIMAS memory layer under the LIBERO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def libero_memory_search(query: str, namespace: str = "libero", k: int = 3) -> list:
    """Search OKTIMAS memory for LIBERO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def libero_get_info() -> dict:
    """Return LIBERO integration info for discovery/registry."""
    return {
        "name": "LIBERO",
        "repo": "https://github.com/Lifelong-Robot-Learning/LIBERO",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBERO_AVAILABLE,
        "load_error": _LIBERO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_libero_available",
            "libero_memory_add",
            "libero_memory_search",
        ],
    }


__all__ = [
    "is_libero_available",
    "libero_memory_add",
    "libero_memory_search",
    "libero_get_info",
]

if _LIBERO_AVAILABLE:
    _logger.info("LIBERO adapter configured")
else:
    _logger.debug("LIBERO adapter not configured")
