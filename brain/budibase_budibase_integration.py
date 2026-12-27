"""budibase integration for OKTIMAS.

budibase (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/budibase/budibase

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BUDIBASE_BUDIBASE_URL',)
_BUDIBASE_BUDIBASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BUDIBASE_BUDIBASE_ENDPOINT = _val
        break
_BUDIBASE_BUDIBASE_AVAILABLE = bool(_BUDIBASE_BUDIBASE_ENDPOINT)
_BUDIBASE_BUDIBASE_IMPORT_ERROR = None if _BUDIBASE_BUDIBASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the budibase adapter"
)


_logger = logging.getLogger("oktimas.budibase_budibase")


def is_budibase_budibase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BUDIBASE_BUDIBASE_AVAILABLE


def budibase_budibase_memory_add(text: str, namespace: str = "budibase_budibase") -> str:
    """Store a note in the OKTIMAS memory layer under the budibase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def budibase_budibase_memory_search(query: str, namespace: str = "budibase_budibase", k: int = 3) -> list:
    """Search OKTIMAS memory for budibase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def budibase_budibase_get_info() -> dict:
    """Return budibase integration info for discovery/registry."""
    return {
        "name": "budibase",
        "repo": "https://github.com/budibase/budibase",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _BUDIBASE_BUDIBASE_AVAILABLE,
        "load_error": _BUDIBASE_BUDIBASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_budibase_budibase_available",
            "budibase_budibase_memory_add",
            "budibase_budibase_memory_search",
        ],
    }


__all__ = [
    "is_budibase_budibase_available",
    "budibase_budibase_memory_add",
    "budibase_budibase_memory_search",
    "budibase_budibase_get_info",
]

if _BUDIBASE_BUDIBASE_AVAILABLE:
    _logger.info("budibase adapter configured")
else:
    _logger.debug("budibase adapter not configured")
