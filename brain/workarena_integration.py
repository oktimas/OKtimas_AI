"""WorkArena integration for OKTIMAS.

WorkArena (Apache-2.0) [B206] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ServiceNow/WorkArena

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WORKARENA_DIR',)
_WORKARENA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WORKARENA_ENDPOINT = _val
        break
_WORKARENA_AVAILABLE = bool(_WORKARENA_ENDPOINT)
_WORKARENA_IMPORT_ERROR = None if _WORKARENA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WorkArena adapter"
)


_logger = logging.getLogger("oktimas.workarena")


def is_workarena_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WORKARENA_AVAILABLE


def workarena_memory_add(text: str, namespace: str = "workarena") -> str:
    """Store a note in the OKTIMAS memory layer under the WorkArena namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def workarena_memory_search(query: str, namespace: str = "workarena", k: int = 3) -> list:
    """Search OKTIMAS memory for WorkArena notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def workarena_get_info() -> dict:
    """Return WorkArena integration info for discovery/registry."""
    return {
        "name": "WorkArena",
        "repo": "https://github.com/ServiceNow/WorkArena",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _WORKARENA_AVAILABLE,
        "load_error": _WORKARENA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_workarena_available",
            "workarena_memory_add",
            "workarena_memory_search",
        ],
    }


__all__ = [
    "is_workarena_available",
    "workarena_memory_add",
    "workarena_memory_search",
    "workarena_get_info",
]

if _WORKARENA_AVAILABLE:
    _logger.info("WorkArena adapter configured")
else:
    _logger.debug("WorkArena adapter not configured")
