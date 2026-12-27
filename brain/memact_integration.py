"""MemAct integration for OKTIMAS.

MemAct (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/adam-bjtu/memact

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMACT_URL',)
_MEMACT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMACT_ENDPOINT = _val
        break
_MEMACT_AVAILABLE = bool(_MEMACT_ENDPOINT)
_MEMACT_IMPORT_ERROR = None if _MEMACT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MemAct adapter"
)


_logger = logging.getLogger("oktimas.memact")


def is_memact_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMACT_AVAILABLE


def memact_memory_add(text: str, namespace: str = "memact") -> str:
    """Store a note in the OKTIMAS memory layer under the MemAct namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memact_memory_search(query: str, namespace: str = "memact", k: int = 3) -> list:
    """Search OKTIMAS memory for MemAct notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memact_get_info() -> dict:
    """Return MemAct integration info for discovery/registry."""
    return {
        "name": "MemAct",
        "repo": "https://github.com/adam-bjtu/memact",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMACT_AVAILABLE,
        "load_error": _MEMACT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memact_available",
            "memact_memory_add",
            "memact_memory_search",
        ],
    }


__all__ = [
    "is_memact_available",
    "memact_memory_add",
    "memact_memory_search",
    "memact_get_info",
]

if _MEMACT_AVAILABLE:
    _logger.info("MemAct adapter configured")
else:
    _logger.debug("MemAct adapter not configured")
