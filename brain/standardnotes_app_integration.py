"""standardnotes/app integration for OKTIMAS.

standardnotes/app (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/standardnotes/app

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STANDARDNOTES_APP_URL',)
_STANDARDNOTES_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STANDARDNOTES_APP_ENDPOINT = _val
        break
_STANDARDNOTES_APP_AVAILABLE = bool(_STANDARDNOTES_APP_ENDPOINT)
_STANDARDNOTES_APP_IMPORT_ERROR = None if _STANDARDNOTES_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the standardnotes/app adapter"
)


_logger = logging.getLogger("oktimas.standardnotes_app")


def is_standardnotes_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STANDARDNOTES_APP_AVAILABLE


def standardnotes_app_memory_add(text: str, namespace: str = "standardnotes_app") -> str:
    """Store a note in the OKTIMAS memory layer under the standardnotes/app namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def standardnotes_app_memory_search(query: str, namespace: str = "standardnotes_app", k: int = 3) -> list:
    """Search OKTIMAS memory for standardnotes/app notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def standardnotes_app_get_info() -> dict:
    """Return standardnotes/app integration info for discovery/registry."""
    return {
        "name": "standardnotes/app",
        "repo": "https://github.com/standardnotes/app",
        "license": "unverified",
        "kind": "adapter",
        "available": _STANDARDNOTES_APP_AVAILABLE,
        "load_error": _STANDARDNOTES_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_standardnotes_app_available",
            "standardnotes_app_memory_add",
            "standardnotes_app_memory_search",
        ],
    }


__all__ = [
    "is_standardnotes_app_available",
    "standardnotes_app_memory_add",
    "standardnotes_app_memory_search",
    "standardnotes_app_get_info",
]

if _STANDARDNOTES_APP_AVAILABLE:
    _logger.info("standardnotes/app adapter configured")
else:
    _logger.debug("standardnotes/app adapter not configured")
