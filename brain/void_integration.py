"""Void integration for OKTIMAS.

Void (unverified) [301] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/voideditor/void

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOID_URL',)
_VOID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOID_ENDPOINT = _val
        break
_VOID_AVAILABLE = bool(_VOID_ENDPOINT)
_VOID_IMPORT_ERROR = None if _VOID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Void adapter"
)


_logger = logging.getLogger("oktimas.void")


def is_void_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOID_AVAILABLE


def void_memory_add(text: str, namespace: str = "void") -> str:
    """Store a note in the OKTIMAS memory layer under the Void namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def void_memory_search(query: str, namespace: str = "void", k: int = 3) -> list:
    """Search OKTIMAS memory for Void notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def void_get_info() -> dict:
    """Return Void integration info for discovery/registry."""
    return {
        "name": "Void",
        "repo": "https://github.com/voideditor/void",
        "license": "unverified",
        "kind": "adapter",
        "available": _VOID_AVAILABLE,
        "load_error": _VOID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_void_available",
            "void_memory_add",
            "void_memory_search",
        ],
    }


__all__ = [
    "is_void_available",
    "void_memory_add",
    "void_memory_search",
    "void_get_info",
]

if _VOID_AVAILABLE:
    _logger.info("Void adapter configured")
else:
    _logger.debug("Void adapter not configured")
