"""dagger integration for OKTIMAS.

dagger (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dagger/dagger

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DAGGER_DAGGER_URL',)
_DAGGER_DAGGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DAGGER_DAGGER_ENDPOINT = _val
        break
_DAGGER_DAGGER_AVAILABLE = bool(_DAGGER_DAGGER_ENDPOINT)
_DAGGER_DAGGER_IMPORT_ERROR = None if _DAGGER_DAGGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dagger adapter"
)


_logger = logging.getLogger("oktimas.dagger_dagger")


def is_dagger_dagger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DAGGER_DAGGER_AVAILABLE


def dagger_dagger_memory_add(text: str, namespace: str = "dagger_dagger") -> str:
    """Store a note in the OKTIMAS memory layer under the dagger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dagger_dagger_memory_search(query: str, namespace: str = "dagger_dagger", k: int = 3) -> list:
    """Search OKTIMAS memory for dagger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dagger_dagger_get_info() -> dict:
    """Return dagger integration info for discovery/registry."""
    return {
        "name": "dagger",
        "repo": "https://github.com/dagger/dagger",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DAGGER_DAGGER_AVAILABLE,
        "load_error": _DAGGER_DAGGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dagger_dagger_available",
            "dagger_dagger_memory_add",
            "dagger_dagger_memory_search",
        ],
    }


__all__ = [
    "is_dagger_dagger_available",
    "dagger_dagger_memory_add",
    "dagger_dagger_memory_search",
    "dagger_dagger_get_info",
]

if _DAGGER_DAGGER_AVAILABLE:
    _logger.info("dagger adapter configured")
else:
    _logger.debug("dagger adapter not configured")
