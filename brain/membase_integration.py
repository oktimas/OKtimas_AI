"""Membase integration for OKTIMAS.

Membase (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/membaseai/membase

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMBASE_URL',)
_MEMBASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMBASE_ENDPOINT = _val
        break
_MEMBASE_AVAILABLE = bool(_MEMBASE_ENDPOINT)
_MEMBASE_IMPORT_ERROR = None if _MEMBASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Membase adapter"
)


_logger = logging.getLogger("oktimas.membase")


def is_membase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMBASE_AVAILABLE


def membase_memory_add(text: str, namespace: str = "membase") -> str:
    """Store a note in the OKTIMAS memory layer under the Membase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def membase_memory_search(query: str, namespace: str = "membase", k: int = 3) -> list:
    """Search OKTIMAS memory for Membase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def membase_get_info() -> dict:
    """Return Membase integration info for discovery/registry."""
    return {
        "name": "Membase",
        "repo": "https://github.com/membaseai/membase",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMBASE_AVAILABLE,
        "load_error": _MEMBASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_membase_available",
            "membase_memory_add",
            "membase_memory_search",
        ],
    }


__all__ = [
    "is_membase_available",
    "membase_memory_add",
    "membase_memory_search",
    "membase_get_info",
]

if _MEMBASE_AVAILABLE:
    _logger.info("Membase adapter configured")
else:
    _logger.debug("Membase adapter not configured")
