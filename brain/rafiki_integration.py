"""Rafiki integration for OKTIMAS.

Rafiki (unverified) [497] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/interledger/rafiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAFIKI_URL',)
_RAFIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAFIKI_ENDPOINT = _val
        break
_RAFIKI_AVAILABLE = bool(_RAFIKI_ENDPOINT)
_RAFIKI_IMPORT_ERROR = None if _RAFIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rafiki adapter"
)


_logger = logging.getLogger("oktimas.rafiki")


def is_rafiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAFIKI_AVAILABLE


def rafiki_memory_add(text: str, namespace: str = "rafiki") -> str:
    """Store a note in the OKTIMAS memory layer under the Rafiki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rafiki_memory_search(query: str, namespace: str = "rafiki", k: int = 3) -> list:
    """Search OKTIMAS memory for Rafiki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rafiki_get_info() -> dict:
    """Return Rafiki integration info for discovery/registry."""
    return {
        "name": "Rafiki",
        "repo": "https://github.com/interledger/rafiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAFIKI_AVAILABLE,
        "load_error": _RAFIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rafiki_available",
            "rafiki_memory_add",
            "rafiki_memory_search",
        ],
    }


__all__ = [
    "is_rafiki_available",
    "rafiki_memory_add",
    "rafiki_memory_search",
    "rafiki_get_info",
]

if _RAFIKI_AVAILABLE:
    _logger.info("Rafiki adapter configured")
else:
    _logger.debug("Rafiki adapter not configured")
