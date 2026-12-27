"""PocketBase integration for OKTIMAS.

PocketBase (MIT) [B298] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pocketbase/pocketbase

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POCKETBASE_URL',)
_POCKETBASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POCKETBASE_ENDPOINT = _val
        break
_POCKETBASE_AVAILABLE = bool(_POCKETBASE_ENDPOINT)
_POCKETBASE_IMPORT_ERROR = None if _POCKETBASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PocketBase adapter"
)


_logger = logging.getLogger("oktimas.pocketbase")


def is_pocketbase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POCKETBASE_AVAILABLE


def pocketbase_memory_add(text: str, namespace: str = "pocketbase") -> str:
    """Store a note in the OKTIMAS memory layer under the PocketBase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pocketbase_memory_search(query: str, namespace: str = "pocketbase", k: int = 3) -> list:
    """Search OKTIMAS memory for PocketBase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pocketbase_get_info() -> dict:
    """Return PocketBase integration info for discovery/registry."""
    return {
        "name": "PocketBase",
        "repo": "https://github.com/pocketbase/pocketbase",
        "license": "MIT",
        "kind": "adapter",
        "available": _POCKETBASE_AVAILABLE,
        "load_error": _POCKETBASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pocketbase_available",
            "pocketbase_memory_add",
            "pocketbase_memory_search",
        ],
    }


__all__ = [
    "is_pocketbase_available",
    "pocketbase_memory_add",
    "pocketbase_memory_search",
    "pocketbase_get_info",
]

if _POCKETBASE_AVAILABLE:
    _logger.info("PocketBase adapter configured")
else:
    _logger.debug("PocketBase adapter not configured")
