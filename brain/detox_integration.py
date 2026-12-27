"""Detox integration for OKTIMAS.

Detox (unverified) [53] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wix/Detox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DETOX_URL',)
_DETOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DETOX_ENDPOINT = _val
        break
_DETOX_AVAILABLE = bool(_DETOX_ENDPOINT)
_DETOX_IMPORT_ERROR = None if _DETOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Detox adapter"
)


_logger = logging.getLogger("oktimas.detox")


def is_detox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DETOX_AVAILABLE


def detox_memory_add(text: str, namespace: str = "detox") -> str:
    """Store a note in the OKTIMAS memory layer under the Detox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def detox_memory_search(query: str, namespace: str = "detox", k: int = 3) -> list:
    """Search OKTIMAS memory for Detox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def detox_get_info() -> dict:
    """Return Detox integration info for discovery/registry."""
    return {
        "name": "Detox",
        "repo": "https://github.com/wix/Detox",
        "license": "unverified",
        "kind": "adapter",
        "available": _DETOX_AVAILABLE,
        "load_error": _DETOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_detox_available",
            "detox_memory_add",
            "detox_memory_search",
        ],
    }


__all__ = [
    "is_detox_available",
    "detox_memory_add",
    "detox_memory_search",
    "detox_get_info",
]

if _DETOX_AVAILABLE:
    _logger.info("Detox adapter configured")
else:
    _logger.debug("Detox adapter not configured")
