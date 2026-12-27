"""refly integration for OKTIMAS.

refly (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/refly-ai/refly

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REFLY_URL',)
_REFLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REFLY_ENDPOINT = _val
        break
_REFLY_AVAILABLE = bool(_REFLY_ENDPOINT)
_REFLY_IMPORT_ERROR = None if _REFLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the refly adapter"
)


_logger = logging.getLogger("oktimas.refly")


def is_refly_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REFLY_AVAILABLE


def refly_memory_add(text: str, namespace: str = "refly") -> str:
    """Store a note in the OKTIMAS memory layer under the refly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def refly_memory_search(query: str, namespace: str = "refly", k: int = 3) -> list:
    """Search OKTIMAS memory for refly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def refly_get_info() -> dict:
    """Return refly integration info for discovery/registry."""
    return {
        "name": "refly",
        "repo": "https://github.com/refly-ai/refly",
        "license": "unverified",
        "kind": "adapter",
        "available": _REFLY_AVAILABLE,
        "load_error": _REFLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_refly_available",
            "refly_memory_add",
            "refly_memory_search",
        ],
    }


__all__ = [
    "is_refly_available",
    "refly_memory_add",
    "refly_memory_search",
    "refly_get_info",
]

if _REFLY_AVAILABLE:
    _logger.info("refly adapter configured")
else:
    _logger.debug("refly adapter not configured")
