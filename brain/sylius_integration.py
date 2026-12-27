"""Sylius integration for OKTIMAS.

Sylius (unverified) [630] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Sylius/Sylius

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SYLIUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYLIUS_ENDPOINT = _val
        break
_SYLIUS_AVAILABLE = bool(_SYLIUS_ENDPOINT)
_SYLIUS_IMPORT_ERROR = None if _SYLIUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sylius adapter"
)


_logger = logging.getLogger("oktimas.sylius")


def is_sylius_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYLIUS_AVAILABLE


def sylius_memory_add(text: str, namespace: str = "sylius") -> str:
    """Store a note in the OKTIMAS memory layer under the Sylius namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sylius_memory_search(query: str, namespace: str = "sylius", k: int = 3) -> list:
    """Search OKTIMAS memory for Sylius notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sylius_get_info() -> dict:
    """Return Sylius integration info for discovery/registry."""
    return {
        "name": "Sylius",
        "repo": "https://github.com/Sylius/Sylius",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYLIUS_AVAILABLE,
        "load_error": _SYLIUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sylius_available",
            "sylius_memory_add",
            "sylius_memory_search",
        ],
    }


__all__ = [
    "is_sylius_available",
    "sylius_memory_add",
    "sylius_memory_search",
    "sylius_get_info",
]

if _SYLIUS_AVAILABLE:
    _logger.info("Sylius adapter configured")
else:
    _logger.debug("Sylius adapter not configured")
