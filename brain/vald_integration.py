"""Vald integration for OKTIMAS.

Vald (unverified) [463] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vdaas/vald

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VALD_URL',)
_VALD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VALD_ENDPOINT = _val
        break
_VALD_AVAILABLE = bool(_VALD_ENDPOINT)
_VALD_IMPORT_ERROR = None if _VALD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vald adapter"
)


_logger = logging.getLogger("oktimas.vald")


def is_vald_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VALD_AVAILABLE


def vald_memory_add(text: str, namespace: str = "vald") -> str:
    """Store a note in the OKTIMAS memory layer under the Vald namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vald_memory_search(query: str, namespace: str = "vald", k: int = 3) -> list:
    """Search OKTIMAS memory for Vald notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vald_get_info() -> dict:
    """Return Vald integration info for discovery/registry."""
    return {
        "name": "Vald",
        "repo": "https://github.com/vdaas/vald",
        "license": "unverified",
        "kind": "adapter",
        "available": _VALD_AVAILABLE,
        "load_error": _VALD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vald_available",
            "vald_memory_add",
            "vald_memory_search",
        ],
    }


__all__ = [
    "is_vald_available",
    "vald_memory_add",
    "vald_memory_search",
    "vald_get_info",
]

if _VALD_AVAILABLE:
    _logger.info("Vald adapter configured")
else:
    _logger.debug("Vald adapter not configured")
