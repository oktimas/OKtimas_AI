"""Blair2004/NexoPOS integration for OKTIMAS.

Blair2004/NexoPOS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Blair2004/NexoPOS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLAIR2004_NEXOPOS_URL',)
_BLAIR2004_NEXOPOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLAIR2004_NEXOPOS_ENDPOINT = _val
        break
_BLAIR2004_NEXOPOS_AVAILABLE = bool(_BLAIR2004_NEXOPOS_ENDPOINT)
_BLAIR2004_NEXOPOS_IMPORT_ERROR = None if _BLAIR2004_NEXOPOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Blair2004/NexoPOS adapter"
)


_logger = logging.getLogger("oktimas.blair2004_nexopos")


def is_blair2004_nexopos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLAIR2004_NEXOPOS_AVAILABLE


def blair2004_nexopos_memory_add(text: str, namespace: str = "blair2004_nexopos") -> str:
    """Store a note in the OKTIMAS memory layer under the Blair2004/NexoPOS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blair2004_nexopos_memory_search(query: str, namespace: str = "blair2004_nexopos", k: int = 3) -> list:
    """Search OKTIMAS memory for Blair2004/NexoPOS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blair2004_nexopos_get_info() -> dict:
    """Return Blair2004/NexoPOS integration info for discovery/registry."""
    return {
        "name": "Blair2004/NexoPOS",
        "repo": "https://github.com/Blair2004/NexoPOS",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLAIR2004_NEXOPOS_AVAILABLE,
        "load_error": _BLAIR2004_NEXOPOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_blair2004_nexopos_available",
            "blair2004_nexopos_memory_add",
            "blair2004_nexopos_memory_search",
        ],
    }


__all__ = [
    "is_blair2004_nexopos_available",
    "blair2004_nexopos_memory_add",
    "blair2004_nexopos_memory_search",
    "blair2004_nexopos_get_info",
]

if _BLAIR2004_NEXOPOS_AVAILABLE:
    _logger.info("Blair2004/NexoPOS adapter configured")
else:
    _logger.debug("Blair2004/NexoPOS adapter not configured")
