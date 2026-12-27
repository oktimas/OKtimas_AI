"""Mem9 integration for OKTIMAS.

Mem9 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mem9-ai/mem9

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEM9_URL',)
_MEM9_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEM9_ENDPOINT = _val
        break
_MEM9_AVAILABLE = bool(_MEM9_ENDPOINT)
_MEM9_IMPORT_ERROR = None if _MEM9_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mem9 adapter"
)


_logger = logging.getLogger("oktimas.mem9")


def is_mem9_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEM9_AVAILABLE


def mem9_memory_add(text: str, namespace: str = "mem9") -> str:
    """Store a note in the OKTIMAS memory layer under the Mem9 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mem9_memory_search(query: str, namespace: str = "mem9", k: int = 3) -> list:
    """Search OKTIMAS memory for Mem9 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mem9_get_info() -> dict:
    """Return Mem9 integration info for discovery/registry."""
    return {
        "name": "Mem9",
        "repo": "https://github.com/mem9-ai/mem9",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEM9_AVAILABLE,
        "load_error": _MEM9_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mem9_available",
            "mem9_memory_add",
            "mem9_memory_search",
        ],
    }


__all__ = [
    "is_mem9_available",
    "mem9_memory_add",
    "mem9_memory_search",
    "mem9_get_info",
]

if _MEM9_AVAILABLE:
    _logger.info("Mem9 adapter configured")
else:
    _logger.debug("Mem9 adapter not configured")
