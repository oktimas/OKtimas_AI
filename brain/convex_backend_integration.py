"""Convex Backend integration for OKTIMAS.

Convex Backend (unverified) [431] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/convex/convex-backend

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONVEX_BACKEND_URL',)
_CONVEX_BACKEND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONVEX_BACKEND_ENDPOINT = _val
        break
_CONVEX_BACKEND_AVAILABLE = bool(_CONVEX_BACKEND_ENDPOINT)
_CONVEX_BACKEND_IMPORT_ERROR = None if _CONVEX_BACKEND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Convex Backend adapter"
)


_logger = logging.getLogger("oktimas.convex_backend")


def is_convex_backend_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONVEX_BACKEND_AVAILABLE


def convex_backend_memory_add(text: str, namespace: str = "convex_backend") -> str:
    """Store a note in the OKTIMAS memory layer under the Convex Backend namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def convex_backend_memory_search(query: str, namespace: str = "convex_backend", k: int = 3) -> list:
    """Search OKTIMAS memory for Convex Backend notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def convex_backend_get_info() -> dict:
    """Return Convex Backend integration info for discovery/registry."""
    return {
        "name": "Convex Backend",
        "repo": "https://github.com/convex/convex-backend",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONVEX_BACKEND_AVAILABLE,
        "load_error": _CONVEX_BACKEND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_convex_backend_available",
            "convex_backend_memory_add",
            "convex_backend_memory_search",
        ],
    }


__all__ = [
    "is_convex_backend_available",
    "convex_backend_memory_add",
    "convex_backend_memory_search",
    "convex_backend_get_info",
]

if _CONVEX_BACKEND_AVAILABLE:
    _logger.info("Convex Backend adapter configured")
else:
    _logger.debug("Convex Backend adapter not configured")
