"""Blackstone integration for OKTIMAS.

Blackstone (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iclrandd/blackstone

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLACKSTONE_URL',)
_BLACKSTONE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLACKSTONE_ENDPOINT = _val
        break
_BLACKSTONE_AVAILABLE = bool(_BLACKSTONE_ENDPOINT)
_BLACKSTONE_IMPORT_ERROR = None if _BLACKSTONE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Blackstone adapter"
)


_logger = logging.getLogger("oktimas.blackstone")


def is_blackstone_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLACKSTONE_AVAILABLE


def blackstone_memory_add(text: str, namespace: str = "blackstone") -> str:
    """Store a note in the OKTIMAS memory layer under the Blackstone namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blackstone_memory_search(query: str, namespace: str = "blackstone", k: int = 3) -> list:
    """Search OKTIMAS memory for Blackstone notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blackstone_get_info() -> dict:
    """Return Blackstone integration info for discovery/registry."""
    return {
        "name": "Blackstone",
        "repo": "https://github.com/iclrandd/blackstone",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLACKSTONE_AVAILABLE,
        "load_error": _BLACKSTONE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_blackstone_available",
            "blackstone_memory_add",
            "blackstone_memory_search",
        ],
    }


__all__ = [
    "is_blackstone_available",
    "blackstone_memory_add",
    "blackstone_memory_search",
    "blackstone_get_info",
]

if _BLACKSTONE_AVAILABLE:
    _logger.info("Blackstone adapter configured")
else:
    _logger.debug("Blackstone adapter not configured")
