"""Mnemory integration for OKTIMAS.

Mnemory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fpytloun/mnemory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MNEMORY_URL',)
_MNEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MNEMORY_ENDPOINT = _val
        break
_MNEMORY_AVAILABLE = bool(_MNEMORY_ENDPOINT)
_MNEMORY_IMPORT_ERROR = None if _MNEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mnemory adapter"
)


_logger = logging.getLogger("oktimas.mnemory")


def is_mnemory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MNEMORY_AVAILABLE


def mnemory_memory_add(text: str, namespace: str = "mnemory") -> str:
    """Store a note in the OKTIMAS memory layer under the Mnemory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mnemory_memory_search(query: str, namespace: str = "mnemory", k: int = 3) -> list:
    """Search OKTIMAS memory for Mnemory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mnemory_get_info() -> dict:
    """Return Mnemory integration info for discovery/registry."""
    return {
        "name": "Mnemory",
        "repo": "https://github.com/fpytloun/mnemory",
        "license": "unverified",
        "kind": "adapter",
        "available": _MNEMORY_AVAILABLE,
        "load_error": _MNEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mnemory_available",
            "mnemory_memory_add",
            "mnemory_memory_search",
        ],
    }


__all__ = [
    "is_mnemory_available",
    "mnemory_memory_add",
    "mnemory_memory_search",
    "mnemory_get_info",
]

if _MNEMORY_AVAILABLE:
    _logger.info("Mnemory adapter configured")
else:
    _logger.debug("Mnemory adapter not configured")
