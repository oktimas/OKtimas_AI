"""Electron integration for OKTIMAS.

Electron (unverified) [522] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/electron/electron

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ELECTRON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELECTRON_ENDPOINT = _val
        break
_ELECTRON_AVAILABLE = bool(_ELECTRON_ENDPOINT)
_ELECTRON_IMPORT_ERROR = None if _ELECTRON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Electron adapter"
)


_logger = logging.getLogger("oktimas.electron")


def is_electron_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELECTRON_AVAILABLE


def electron_memory_add(text: str, namespace: str = "electron") -> str:
    """Store a note in the OKTIMAS memory layer under the Electron namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def electron_memory_search(query: str, namespace: str = "electron", k: int = 3) -> list:
    """Search OKTIMAS memory for Electron notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def electron_get_info() -> dict:
    """Return Electron integration info for discovery/registry."""
    return {
        "name": "Electron",
        "repo": "https://github.com/electron/electron",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELECTRON_AVAILABLE,
        "load_error": _ELECTRON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_electron_available",
            "electron_memory_add",
            "electron_memory_search",
        ],
    }


__all__ = [
    "is_electron_available",
    "electron_memory_add",
    "electron_memory_search",
    "electron_get_info",
]

if _ELECTRON_AVAILABLE:
    _logger.info("Electron adapter configured")
else:
    _logger.debug("Electron adapter not configured")
