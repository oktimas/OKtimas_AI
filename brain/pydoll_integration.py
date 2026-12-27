"""Pydoll integration for OKTIMAS.

Pydoll (unverified) [35] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/autoscrape-labs/pydoll

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYDOLL_URL',)
_PYDOLL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYDOLL_ENDPOINT = _val
        break
_PYDOLL_AVAILABLE = bool(_PYDOLL_ENDPOINT)
_PYDOLL_IMPORT_ERROR = None if _PYDOLL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Pydoll adapter"
)


_logger = logging.getLogger("oktimas.pydoll")


def is_pydoll_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYDOLL_AVAILABLE


def pydoll_memory_add(text: str, namespace: str = "pydoll") -> str:
    """Store a note in the OKTIMAS memory layer under the Pydoll namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pydoll_memory_search(query: str, namespace: str = "pydoll", k: int = 3) -> list:
    """Search OKTIMAS memory for Pydoll notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pydoll_get_info() -> dict:
    """Return Pydoll integration info for discovery/registry."""
    return {
        "name": "Pydoll",
        "repo": "https://github.com/autoscrape-labs/pydoll",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYDOLL_AVAILABLE,
        "load_error": _PYDOLL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pydoll_available",
            "pydoll_memory_add",
            "pydoll_memory_search",
        ],
    }


__all__ = [
    "is_pydoll_available",
    "pydoll_memory_add",
    "pydoll_memory_search",
    "pydoll_get_info",
]

if _PYDOLL_AVAILABLE:
    _logger.info("Pydoll adapter configured")
else:
    _logger.debug("Pydoll adapter not configured")
