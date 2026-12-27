"""ShowUI integration for OKTIMAS.

ShowUI (unverified) [1] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/showlab/ShowUI

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHOWUI_URL',)
_SHOWUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHOWUI_ENDPOINT = _val
        break
_SHOWUI_AVAILABLE = bool(_SHOWUI_ENDPOINT)
_SHOWUI_IMPORT_ERROR = None if _SHOWUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ShowUI adapter"
)


_logger = logging.getLogger("oktimas.showui")


def is_showui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHOWUI_AVAILABLE


def showui_memory_add(text: str, namespace: str = "showui") -> str:
    """Store a note in the OKTIMAS memory layer under the ShowUI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def showui_memory_search(query: str, namespace: str = "showui", k: int = 3) -> list:
    """Search OKTIMAS memory for ShowUI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def showui_get_info() -> dict:
    """Return ShowUI integration info for discovery/registry."""
    return {
        "name": "ShowUI",
        "repo": "https://github.com/showlab/ShowUI",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHOWUI_AVAILABLE,
        "load_error": _SHOWUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_showui_available",
            "showui_memory_add",
            "showui_memory_search",
        ],
    }


__all__ = [
    "is_showui_available",
    "showui_memory_add",
    "showui_memory_search",
    "showui_get_info",
]

if _SHOWUI_AVAILABLE:
    _logger.info("ShowUI adapter configured")
else:
    _logger.debug("ShowUI adapter not configured")
