"""Ghost Finance integration for OKTIMAS.

Ghost Finance (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/clementdigital3/ghost-finance

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GHOST_FINANCE_URL',)
_GHOST_FINANCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GHOST_FINANCE_ENDPOINT = _val
        break
_GHOST_FINANCE_AVAILABLE = bool(_GHOST_FINANCE_ENDPOINT)
_GHOST_FINANCE_IMPORT_ERROR = None if _GHOST_FINANCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ghost Finance adapter"
)


_logger = logging.getLogger("oktimas.ghost_finance")


def is_ghost_finance_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GHOST_FINANCE_AVAILABLE


def ghost_finance_memory_add(text: str, namespace: str = "ghost_finance") -> str:
    """Store a note in the OKTIMAS memory layer under the Ghost Finance namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ghost_finance_memory_search(query: str, namespace: str = "ghost_finance", k: int = 3) -> list:
    """Search OKTIMAS memory for Ghost Finance notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ghost_finance_get_info() -> dict:
    """Return Ghost Finance integration info for discovery/registry."""
    return {
        "name": "Ghost Finance",
        "repo": "https://github.com/clementdigital3/ghost-finance",
        "license": "unverified",
        "kind": "adapter",
        "available": _GHOST_FINANCE_AVAILABLE,
        "load_error": _GHOST_FINANCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ghost_finance_available",
            "ghost_finance_memory_add",
            "ghost_finance_memory_search",
        ],
    }


__all__ = [
    "is_ghost_finance_available",
    "ghost_finance_memory_add",
    "ghost_finance_memory_search",
    "ghost_finance_get_info",
]

if _GHOST_FINANCE_AVAILABLE:
    _logger.info("Ghost Finance adapter configured")
else:
    _logger.debug("Ghost Finance adapter not configured")
