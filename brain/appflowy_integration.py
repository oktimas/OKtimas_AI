"""AppFlowy integration for OKTIMAS.

AppFlowy (unverified) [743] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AppFlowy-IO/AppFlowy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_APPFLOWY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APPFLOWY_ENDPOINT = _val
        break
_APPFLOWY_AVAILABLE = bool(_APPFLOWY_ENDPOINT)
_APPFLOWY_IMPORT_ERROR = None if _APPFLOWY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AppFlowy adapter"
)


_logger = logging.getLogger("oktimas.appflowy")


def is_appflowy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APPFLOWY_AVAILABLE


def appflowy_memory_add(text: str, namespace: str = "appflowy") -> str:
    """Store a note in the OKTIMAS memory layer under the AppFlowy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def appflowy_memory_search(query: str, namespace: str = "appflowy", k: int = 3) -> list:
    """Search OKTIMAS memory for AppFlowy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def appflowy_get_info() -> dict:
    """Return AppFlowy integration info for discovery/registry."""
    return {
        "name": "AppFlowy",
        "repo": "https://github.com/AppFlowy-IO/AppFlowy",
        "license": "unverified",
        "kind": "adapter",
        "available": _APPFLOWY_AVAILABLE,
        "load_error": _APPFLOWY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_appflowy_available",
            "appflowy_memory_add",
            "appflowy_memory_search",
        ],
    }


__all__ = [
    "is_appflowy_available",
    "appflowy_memory_add",
    "appflowy_memory_search",
    "appflowy_get_info",
]

if _APPFLOWY_AVAILABLE:
    _logger.info("AppFlowy adapter configured")
else:
    _logger.debug("AppFlowy adapter not configured")
