"""Akash integration for OKTIMAS.

Akash (unverified) [415] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/akash-network/node

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AKASH_URL',)
_AKASH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AKASH_ENDPOINT = _val
        break
_AKASH_AVAILABLE = bool(_AKASH_ENDPOINT)
_AKASH_IMPORT_ERROR = None if _AKASH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Akash adapter"
)


_logger = logging.getLogger("oktimas.akash")


def is_akash_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AKASH_AVAILABLE


def akash_memory_add(text: str, namespace: str = "akash") -> str:
    """Store a note in the OKTIMAS memory layer under the Akash namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def akash_memory_search(query: str, namespace: str = "akash", k: int = 3) -> list:
    """Search OKTIMAS memory for Akash notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def akash_get_info() -> dict:
    """Return Akash integration info for discovery/registry."""
    return {
        "name": "Akash",
        "repo": "https://github.com/akash-network/node",
        "license": "unverified",
        "kind": "adapter",
        "available": _AKASH_AVAILABLE,
        "load_error": _AKASH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_akash_available",
            "akash_memory_add",
            "akash_memory_search",
        ],
    }


__all__ = [
    "is_akash_available",
    "akash_memory_add",
    "akash_memory_search",
    "akash_get_info",
]

if _AKASH_AVAILABLE:
    _logger.info("Akash adapter configured")
else:
    _logger.debug("Akash adapter not configured")
