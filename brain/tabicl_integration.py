"""TabICL integration for OKTIMAS.

TabICL (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/soda-inria/tabicl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TABICL_URL',)
_TABICL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TABICL_ENDPOINT = _val
        break
_TABICL_AVAILABLE = bool(_TABICL_ENDPOINT)
_TABICL_IMPORT_ERROR = None if _TABICL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TabICL adapter"
)


_logger = logging.getLogger("oktimas.tabicl")


def is_tabicl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TABICL_AVAILABLE


def tabicl_memory_add(text: str, namespace: str = "tabicl") -> str:
    """Store a note in the OKTIMAS memory layer under the TabICL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tabicl_memory_search(query: str, namespace: str = "tabicl", k: int = 3) -> list:
    """Search OKTIMAS memory for TabICL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tabicl_get_info() -> dict:
    """Return TabICL integration info for discovery/registry."""
    return {
        "name": "TabICL",
        "repo": "https://github.com/soda-inria/tabicl",
        "license": "unverified",
        "kind": "adapter",
        "available": _TABICL_AVAILABLE,
        "load_error": _TABICL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tabicl_available",
            "tabicl_memory_add",
            "tabicl_memory_search",
        ],
    }


__all__ = [
    "is_tabicl_available",
    "tabicl_memory_add",
    "tabicl_memory_search",
    "tabicl_get_info",
]

if _TABICL_AVAILABLE:
    _logger.info("TabICL adapter configured")
else:
    _logger.debug("TabICL adapter not configured")
