"""ZerePy integration for OKTIMAS.

ZerePy (unverified) [491] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/blorm-network/ZerePy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZEREPY_URL',)
_ZEREPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZEREPY_ENDPOINT = _val
        break
_ZEREPY_AVAILABLE = bool(_ZEREPY_ENDPOINT)
_ZEREPY_IMPORT_ERROR = None if _ZEREPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ZerePy adapter"
)


_logger = logging.getLogger("oktimas.zerepy")


def is_zerepy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZEREPY_AVAILABLE


def zerepy_memory_add(text: str, namespace: str = "zerepy") -> str:
    """Store a note in the OKTIMAS memory layer under the ZerePy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zerepy_memory_search(query: str, namespace: str = "zerepy", k: int = 3) -> list:
    """Search OKTIMAS memory for ZerePy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zerepy_get_info() -> dict:
    """Return ZerePy integration info for discovery/registry."""
    return {
        "name": "ZerePy",
        "repo": "https://github.com/blorm-network/ZerePy",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZEREPY_AVAILABLE,
        "load_error": _ZEREPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zerepy_available",
            "zerepy_memory_add",
            "zerepy_memory_search",
        ],
    }


__all__ = [
    "is_zerepy_available",
    "zerepy_memory_add",
    "zerepy_memory_search",
    "zerepy_get_info",
]

if _ZEREPY_AVAILABLE:
    _logger.info("ZerePy adapter configured")
else:
    _logger.debug("ZerePy adapter not configured")
