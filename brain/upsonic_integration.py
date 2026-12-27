"""Upsonic integration for OKTIMAS.

Upsonic (unverified) [337] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Upsonic/Upsonic

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UPSONIC_URL',)
_UPSONIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UPSONIC_ENDPOINT = _val
        break
_UPSONIC_AVAILABLE = bool(_UPSONIC_ENDPOINT)
_UPSONIC_IMPORT_ERROR = None if _UPSONIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Upsonic adapter"
)


_logger = logging.getLogger("oktimas.upsonic")


def is_upsonic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UPSONIC_AVAILABLE


def upsonic_memory_add(text: str, namespace: str = "upsonic") -> str:
    """Store a note in the OKTIMAS memory layer under the Upsonic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def upsonic_memory_search(query: str, namespace: str = "upsonic", k: int = 3) -> list:
    """Search OKTIMAS memory for Upsonic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def upsonic_get_info() -> dict:
    """Return Upsonic integration info for discovery/registry."""
    return {
        "name": "Upsonic",
        "repo": "https://github.com/Upsonic/Upsonic",
        "license": "unverified",
        "kind": "adapter",
        "available": _UPSONIC_AVAILABLE,
        "load_error": _UPSONIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_upsonic_available",
            "upsonic_memory_add",
            "upsonic_memory_search",
        ],
    }


__all__ = [
    "is_upsonic_available",
    "upsonic_memory_add",
    "upsonic_memory_search",
    "upsonic_get_info",
]

if _UPSONIC_AVAILABLE:
    _logger.info("Upsonic adapter configured")
else:
    _logger.debug("Upsonic adapter not configured")
