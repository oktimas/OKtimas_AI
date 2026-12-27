"""0xMemory integration for OKTIMAS.

0xMemory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/0xmemory/0xmemory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R_0XMEMORY_URL',)
_R_0XMEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R_0XMEMORY_ENDPOINT = _val
        break
_R_0XMEMORY_AVAILABLE = bool(_R_0XMEMORY_ENDPOINT)
_R_0XMEMORY_IMPORT_ERROR = None if _R_0XMEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the 0xMemory adapter"
)


_logger = logging.getLogger("oktimas.r_0xmemory")


def is_r_0xmemory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R_0XMEMORY_AVAILABLE


def r_0xmemory_memory_add(text: str, namespace: str = "r_0xmemory") -> str:
    """Store a note in the OKTIMAS memory layer under the 0xMemory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r_0xmemory_memory_search(query: str, namespace: str = "r_0xmemory", k: int = 3) -> list:
    """Search OKTIMAS memory for 0xMemory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r_0xmemory_get_info() -> dict:
    """Return 0xMemory integration info for discovery/registry."""
    return {
        "name": "0xMemory",
        "repo": "https://github.com/0xmemory/0xmemory",
        "license": "unverified",
        "kind": "adapter",
        "available": _R_0XMEMORY_AVAILABLE,
        "load_error": _R_0XMEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r_0xmemory_available",
            "r_0xmemory_memory_add",
            "r_0xmemory_memory_search",
        ],
    }


__all__ = [
    "is_r_0xmemory_available",
    "r_0xmemory_memory_add",
    "r_0xmemory_memory_search",
    "r_0xmemory_get_info",
]

if _R_0XMEMORY_AVAILABLE:
    _logger.info("0xMemory adapter configured")
else:
    _logger.debug("0xMemory adapter not configured")
