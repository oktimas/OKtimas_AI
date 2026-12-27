"""TabbyAPI integration for OKTIMAS.

TabbyAPI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/theroyallab/tabbyapi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TABBYAPI_URL',)
_TABBYAPI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TABBYAPI_ENDPOINT = _val
        break
_TABBYAPI_AVAILABLE = bool(_TABBYAPI_ENDPOINT)
_TABBYAPI_IMPORT_ERROR = None if _TABBYAPI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TabbyAPI adapter"
)


_logger = logging.getLogger("oktimas.tabbyapi")


def is_tabbyapi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TABBYAPI_AVAILABLE


def tabbyapi_memory_add(text: str, namespace: str = "tabbyapi") -> str:
    """Store a note in the OKTIMAS memory layer under the TabbyAPI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tabbyapi_memory_search(query: str, namespace: str = "tabbyapi", k: int = 3) -> list:
    """Search OKTIMAS memory for TabbyAPI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tabbyapi_get_info() -> dict:
    """Return TabbyAPI integration info for discovery/registry."""
    return {
        "name": "TabbyAPI",
        "repo": "https://github.com/theroyallab/tabbyapi",
        "license": "unverified",
        "kind": "adapter",
        "available": _TABBYAPI_AVAILABLE,
        "load_error": _TABBYAPI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tabbyapi_available",
            "tabbyapi_memory_add",
            "tabbyapi_memory_search",
        ],
    }


__all__ = [
    "is_tabbyapi_available",
    "tabbyapi_memory_add",
    "tabbyapi_memory_search",
    "tabbyapi_get_info",
]

if _TABBYAPI_AVAILABLE:
    _logger.info("TabbyAPI adapter configured")
else:
    _logger.debug("TabbyAPI adapter not configured")
