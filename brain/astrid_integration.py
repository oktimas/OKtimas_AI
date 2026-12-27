"""astrid integration for OKTIMAS.

astrid (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/astrid-runtime/astrid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASTRID_URL',)
_ASTRID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASTRID_ENDPOINT = _val
        break
_ASTRID_AVAILABLE = bool(_ASTRID_ENDPOINT)
_ASTRID_IMPORT_ERROR = None if _ASTRID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the astrid adapter"
)


_logger = logging.getLogger("oktimas.astrid")


def is_astrid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASTRID_AVAILABLE


def astrid_memory_add(text: str, namespace: str = "astrid") -> str:
    """Store a note in the OKTIMAS memory layer under the astrid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def astrid_memory_search(query: str, namespace: str = "astrid", k: int = 3) -> list:
    """Search OKTIMAS memory for astrid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def astrid_get_info() -> dict:
    """Return astrid integration info for discovery/registry."""
    return {
        "name": "astrid",
        "repo": "https://github.com/astrid-runtime/astrid",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASTRID_AVAILABLE,
        "load_error": _ASTRID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_astrid_available",
            "astrid_memory_add",
            "astrid_memory_search",
        ],
    }


__all__ = [
    "is_astrid_available",
    "astrid_memory_add",
    "astrid_memory_search",
    "astrid_get_info",
]

if _ASTRID_AVAILABLE:
    _logger.info("astrid adapter configured")
else:
    _logger.debug("astrid adapter not configured")
