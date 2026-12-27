"""Litestar integration for OKTIMAS.

Litestar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/litestar-org/litestar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LITESTAR_URL',)
_LITESTAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LITESTAR_ENDPOINT = _val
        break
_LITESTAR_AVAILABLE = bool(_LITESTAR_ENDPOINT)
_LITESTAR_IMPORT_ERROR = None if _LITESTAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Litestar adapter"
)


_logger = logging.getLogger("oktimas.litestar")


def is_litestar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LITESTAR_AVAILABLE


def litestar_memory_add(text: str, namespace: str = "litestar") -> str:
    """Store a note in the OKTIMAS memory layer under the Litestar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def litestar_memory_search(query: str, namespace: str = "litestar", k: int = 3) -> list:
    """Search OKTIMAS memory for Litestar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def litestar_get_info() -> dict:
    """Return Litestar integration info for discovery/registry."""
    return {
        "name": "Litestar",
        "repo": "https://github.com/litestar-org/litestar",
        "license": "unverified",
        "kind": "adapter",
        "available": _LITESTAR_AVAILABLE,
        "load_error": _LITESTAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_litestar_available",
            "litestar_memory_add",
            "litestar_memory_search",
        ],
    }


__all__ = [
    "is_litestar_available",
    "litestar_memory_add",
    "litestar_memory_search",
    "litestar_get_info",
]

if _LITESTAR_AVAILABLE:
    _logger.info("Litestar adapter configured")
else:
    _logger.debug("Litestar adapter not configured")
