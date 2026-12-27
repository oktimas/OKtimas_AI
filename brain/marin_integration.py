"""Marin integration for OKTIMAS.

Marin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/marin-community/marin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MARIN_URL',)
_MARIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MARIN_ENDPOINT = _val
        break
_MARIN_AVAILABLE = bool(_MARIN_ENDPOINT)
_MARIN_IMPORT_ERROR = None if _MARIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Marin adapter"
)


_logger = logging.getLogger("oktimas.marin")


def is_marin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MARIN_AVAILABLE


def marin_memory_add(text: str, namespace: str = "marin") -> str:
    """Store a note in the OKTIMAS memory layer under the Marin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marin_memory_search(query: str, namespace: str = "marin", k: int = 3) -> list:
    """Search OKTIMAS memory for Marin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marin_get_info() -> dict:
    """Return Marin integration info for discovery/registry."""
    return {
        "name": "Marin",
        "repo": "https://github.com/marin-community/marin",
        "license": "unverified",
        "kind": "adapter",
        "available": _MARIN_AVAILABLE,
        "load_error": _MARIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_marin_available",
            "marin_memory_add",
            "marin_memory_search",
        ],
    }


__all__ = [
    "is_marin_available",
    "marin_memory_add",
    "marin_memory_search",
    "marin_get_info",
]

if _MARIN_AVAILABLE:
    _logger.info("Marin adapter configured")
else:
    _logger.debug("Marin adapter not configured")
