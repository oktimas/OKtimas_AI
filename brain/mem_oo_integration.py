"""Mem-oo integration for OKTIMAS.

Mem-oo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pragmatic-objects/oo-memoized

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEM_OO_URL',)
_MEM_OO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEM_OO_ENDPOINT = _val
        break
_MEM_OO_AVAILABLE = bool(_MEM_OO_ENDPOINT)
_MEM_OO_IMPORT_ERROR = None if _MEM_OO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mem-oo adapter"
)


_logger = logging.getLogger("oktimas.mem_oo")


def is_mem_oo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEM_OO_AVAILABLE


def mem_oo_memory_add(text: str, namespace: str = "mem_oo") -> str:
    """Store a note in the OKTIMAS memory layer under the Mem-oo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mem_oo_memory_search(query: str, namespace: str = "mem_oo", k: int = 3) -> list:
    """Search OKTIMAS memory for Mem-oo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mem_oo_get_info() -> dict:
    """Return Mem-oo integration info for discovery/registry."""
    return {
        "name": "Mem-oo",
        "repo": "https://github.com/pragmatic-objects/oo-memoized",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEM_OO_AVAILABLE,
        "load_error": _MEM_OO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mem_oo_available",
            "mem_oo_memory_add",
            "mem_oo_memory_search",
        ],
    }


__all__ = [
    "is_mem_oo_available",
    "mem_oo_memory_add",
    "mem_oo_memory_search",
    "mem_oo_get_info",
]

if _MEM_OO_AVAILABLE:
    _logger.info("Mem-oo adapter configured")
else:
    _logger.debug("Mem-oo adapter not configured")
