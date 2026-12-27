"""memex integration for OKTIMAS.

memex (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/memex-lab/memex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMEX_URL',)
_MEMEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMEX_ENDPOINT = _val
        break
_MEMEX_AVAILABLE = bool(_MEMEX_ENDPOINT)
_MEMEX_IMPORT_ERROR = None if _MEMEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the memex adapter"
)


_logger = logging.getLogger("oktimas.memex")


def is_memex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMEX_AVAILABLE


def memex_memory_add(text: str, namespace: str = "memex") -> str:
    """Store a note in the OKTIMAS memory layer under the memex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memex_memory_search(query: str, namespace: str = "memex", k: int = 3) -> list:
    """Search OKTIMAS memory for memex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memex_get_info() -> dict:
    """Return memex integration info for discovery/registry."""
    return {
        "name": "memex",
        "repo": "https://github.com/memex-lab/memex",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMEX_AVAILABLE,
        "load_error": _MEMEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memex_available",
            "memex_memory_add",
            "memex_memory_search",
        ],
    }


__all__ = [
    "is_memex_available",
    "memex_memory_add",
    "memex_memory_search",
    "memex_get_info",
]

if _MEMEX_AVAILABLE:
    _logger.info("memex adapter configured")
else:
    _logger.debug("memex adapter not configured")
