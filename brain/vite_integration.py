"""Vite integration for OKTIMAS.

Vite (unverified) [499] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vitejs/vite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VITE_ENDPOINT = _val
        break
_VITE_AVAILABLE = bool(_VITE_ENDPOINT)
_VITE_IMPORT_ERROR = None if _VITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vite adapter"
)


_logger = logging.getLogger("oktimas.vite")


def is_vite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VITE_AVAILABLE


def vite_memory_add(text: str, namespace: str = "vite") -> str:
    """Store a note in the OKTIMAS memory layer under the Vite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vite_memory_search(query: str, namespace: str = "vite", k: int = 3) -> list:
    """Search OKTIMAS memory for Vite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vite_get_info() -> dict:
    """Return Vite integration info for discovery/registry."""
    return {
        "name": "Vite",
        "repo": "https://github.com/vitejs/vite",
        "license": "unverified",
        "kind": "adapter",
        "available": _VITE_AVAILABLE,
        "load_error": _VITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vite_available",
            "vite_memory_add",
            "vite_memory_search",
        ],
    }


__all__ = [
    "is_vite_available",
    "vite_memory_add",
    "vite_memory_search",
    "vite_get_info",
]

if _VITE_AVAILABLE:
    _logger.info("Vite adapter configured")
else:
    _logger.debug("Vite adapter not configured")
