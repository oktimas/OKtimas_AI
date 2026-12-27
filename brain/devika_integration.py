"""Devika integration for OKTIMAS.

Devika (unverified) [460] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stitionai/devika

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DEVIKA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEVIKA_ENDPOINT = _val
        break
_DEVIKA_AVAILABLE = bool(_DEVIKA_ENDPOINT)
_DEVIKA_IMPORT_ERROR = None if _DEVIKA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Devika adapter"
)


_logger = logging.getLogger("oktimas.devika")


def is_devika_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEVIKA_AVAILABLE


def devika_memory_add(text: str, namespace: str = "devika") -> str:
    """Store a note in the OKTIMAS memory layer under the Devika namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def devika_memory_search(query: str, namespace: str = "devika", k: int = 3) -> list:
    """Search OKTIMAS memory for Devika notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def devika_get_info() -> dict:
    """Return Devika integration info for discovery/registry."""
    return {
        "name": "Devika",
        "repo": "https://github.com/stitionai/devika",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEVIKA_AVAILABLE,
        "load_error": _DEVIKA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_devika_available",
            "devika_memory_add",
            "devika_memory_search",
        ],
    }


__all__ = [
    "is_devika_available",
    "devika_memory_add",
    "devika_memory_search",
    "devika_get_info",
]

if _DEVIKA_AVAILABLE:
    _logger.info("Devika adapter configured")
else:
    _logger.debug("Devika adapter not configured")
