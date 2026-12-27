"""Budibase integration for OKTIMAS.

Budibase (GPL-3.0) [B294] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Budibase/budibase

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BUDIBASE_URL',)
_BUDIBASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BUDIBASE_ENDPOINT = _val
        break
_BUDIBASE_AVAILABLE = bool(_BUDIBASE_ENDPOINT)
_BUDIBASE_IMPORT_ERROR = None if _BUDIBASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Budibase adapter"
)


_logger = logging.getLogger("oktimas.budibase")


def is_budibase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BUDIBASE_AVAILABLE


def budibase_memory_add(text: str, namespace: str = "budibase") -> str:
    """Store a note in the OKTIMAS memory layer under the Budibase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def budibase_memory_search(query: str, namespace: str = "budibase", k: int = 3) -> list:
    """Search OKTIMAS memory for Budibase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def budibase_get_info() -> dict:
    """Return Budibase integration info for discovery/registry."""
    return {
        "name": "Budibase",
        "repo": "https://github.com/Budibase/budibase",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _BUDIBASE_AVAILABLE,
        "load_error": _BUDIBASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_budibase_available",
            "budibase_memory_add",
            "budibase_memory_search",
        ],
    }


__all__ = [
    "is_budibase_available",
    "budibase_memory_add",
    "budibase_memory_search",
    "budibase_get_info",
]

if _BUDIBASE_AVAILABLE:
    _logger.info("Budibase adapter configured")
else:
    _logger.debug("Budibase adapter not configured")
