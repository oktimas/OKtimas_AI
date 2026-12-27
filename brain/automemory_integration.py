"""AutoMemory integration for OKTIMAS.

AutoMemory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HKUDS/AutoMemory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOMEMORY_URL',)
_AUTOMEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOMEMORY_ENDPOINT = _val
        break
_AUTOMEMORY_AVAILABLE = bool(_AUTOMEMORY_ENDPOINT)
_AUTOMEMORY_IMPORT_ERROR = None if _AUTOMEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoMemory adapter"
)


_logger = logging.getLogger("oktimas.automemory")


def is_automemory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOMEMORY_AVAILABLE


def automemory_memory_add(text: str, namespace: str = "automemory") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoMemory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def automemory_memory_search(query: str, namespace: str = "automemory", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoMemory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def automemory_get_info() -> dict:
    """Return AutoMemory integration info for discovery/registry."""
    return {
        "name": "AutoMemory",
        "repo": "https://github.com/HKUDS/AutoMemory",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOMEMORY_AVAILABLE,
        "load_error": _AUTOMEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_automemory_available",
            "automemory_memory_add",
            "automemory_memory_search",
        ],
    }


__all__ = [
    "is_automemory_available",
    "automemory_memory_add",
    "automemory_memory_search",
    "automemory_get_info",
]

if _AUTOMEMORY_AVAILABLE:
    _logger.info("AutoMemory adapter configured")
else:
    _logger.debug("AutoMemory adapter not configured")
