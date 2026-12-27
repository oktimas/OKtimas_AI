"""Vane integration for OKTIMAS.

Vane (MIT) [67] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ItzCrazyKns/Vane

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VANE_URL',)
_VANE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VANE_ENDPOINT = _val
        break
_VANE_AVAILABLE = bool(_VANE_ENDPOINT)
_VANE_IMPORT_ERROR = None if _VANE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vane adapter"
)


_logger = logging.getLogger("oktimas.vane")


def is_vane_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VANE_AVAILABLE


def vane_memory_add(text: str, namespace: str = "vane") -> str:
    """Store a note in the OKTIMAS memory layer under the Vane namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vane_memory_search(query: str, namespace: str = "vane", k: int = 3) -> list:
    """Search OKTIMAS memory for Vane notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vane_get_info() -> dict:
    """Return Vane integration info for discovery/registry."""
    return {
        "name": "Vane",
        "repo": "https://github.com/ItzCrazyKns/Vane",
        "license": "MIT",
        "kind": "adapter",
        "available": _VANE_AVAILABLE,
        "load_error": _VANE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vane_available",
            "vane_memory_add",
            "vane_memory_search",
        ],
    }


__all__ = [
    "is_vane_available",
    "vane_memory_add",
    "vane_memory_search",
    "vane_get_info",
]

if _VANE_AVAILABLE:
    _logger.info("Vane adapter configured")
else:
    _logger.debug("Vane adapter not configured")
