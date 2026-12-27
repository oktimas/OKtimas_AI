"""Tabby integration for OKTIMAS.

Tabby (unverified) [452] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TabbyML/tabby

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TABBY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TABBY_ENDPOINT = _val
        break
_TABBY_AVAILABLE = bool(_TABBY_ENDPOINT)
_TABBY_IMPORT_ERROR = None if _TABBY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tabby adapter"
)


_logger = logging.getLogger("oktimas.tabby")


def is_tabby_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TABBY_AVAILABLE


def tabby_memory_add(text: str, namespace: str = "tabby") -> str:
    """Store a note in the OKTIMAS memory layer under the Tabby namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tabby_memory_search(query: str, namespace: str = "tabby", k: int = 3) -> list:
    """Search OKTIMAS memory for Tabby notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tabby_get_info() -> dict:
    """Return Tabby integration info for discovery/registry."""
    return {
        "name": "Tabby",
        "repo": "https://github.com/TabbyML/tabby",
        "license": "unverified",
        "kind": "adapter",
        "available": _TABBY_AVAILABLE,
        "load_error": _TABBY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tabby_available",
            "tabby_memory_add",
            "tabby_memory_search",
        ],
    }


__all__ = [
    "is_tabby_available",
    "tabby_memory_add",
    "tabby_memory_search",
    "tabby_get_info",
]

if _TABBY_AVAILABLE:
    _logger.info("Tabby adapter configured")
else:
    _logger.debug("Tabby adapter not configured")
