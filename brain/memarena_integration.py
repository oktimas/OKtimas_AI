"""MemArena integration for OKTIMAS.

MemArena (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zexuehe/memoryarena

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMARENA_URL',)
_MEMARENA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMARENA_ENDPOINT = _val
        break
_MEMARENA_AVAILABLE = bool(_MEMARENA_ENDPOINT)
_MEMARENA_IMPORT_ERROR = None if _MEMARENA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MemArena adapter"
)


_logger = logging.getLogger("oktimas.memarena")


def is_memarena_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMARENA_AVAILABLE


def memarena_memory_add(text: str, namespace: str = "memarena") -> str:
    """Store a note in the OKTIMAS memory layer under the MemArena namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memarena_memory_search(query: str, namespace: str = "memarena", k: int = 3) -> list:
    """Search OKTIMAS memory for MemArena notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memarena_get_info() -> dict:
    """Return MemArena integration info for discovery/registry."""
    return {
        "name": "MemArena",
        "repo": "https://github.com/zexuehe/memoryarena",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMARENA_AVAILABLE,
        "load_error": _MEMARENA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memarena_available",
            "memarena_memory_add",
            "memarena_memory_search",
        ],
    }


__all__ = [
    "is_memarena_available",
    "memarena_memory_add",
    "memarena_memory_search",
    "memarena_get_info",
]

if _MEMARENA_AVAILABLE:
    _logger.info("MemArena adapter configured")
else:
    _logger.debug("MemArena adapter not configured")
