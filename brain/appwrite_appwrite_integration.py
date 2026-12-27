"""appwrite integration for OKTIMAS.

appwrite (license BSD-3-Clause) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/appwrite/appwrite

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APPWRITE_APPWRITE_URL',)
_APPWRITE_APPWRITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APPWRITE_APPWRITE_ENDPOINT = _val
        break
_APPWRITE_APPWRITE_AVAILABLE = bool(_APPWRITE_APPWRITE_ENDPOINT)
_APPWRITE_APPWRITE_IMPORT_ERROR = None if _APPWRITE_APPWRITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the appwrite adapter"
)


_logger = logging.getLogger("oktimas.appwrite_appwrite")


def is_appwrite_appwrite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APPWRITE_APPWRITE_AVAILABLE


def appwrite_appwrite_memory_add(text: str, namespace: str = "appwrite_appwrite") -> str:
    """Store a note in the OKTIMAS memory layer under the appwrite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def appwrite_appwrite_memory_search(query: str, namespace: str = "appwrite_appwrite", k: int = 3) -> list:
    """Search OKTIMAS memory for appwrite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def appwrite_appwrite_get_info() -> dict:
    """Return appwrite integration info for discovery/registry."""
    return {
        "name": "appwrite",
        "repo": "https://github.com/appwrite/appwrite",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _APPWRITE_APPWRITE_AVAILABLE,
        "load_error": _APPWRITE_APPWRITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_appwrite_appwrite_available",
            "appwrite_appwrite_memory_add",
            "appwrite_appwrite_memory_search",
        ],
    }


__all__ = [
    "is_appwrite_appwrite_available",
    "appwrite_appwrite_memory_add",
    "appwrite_appwrite_memory_search",
    "appwrite_appwrite_get_info",
]

if _APPWRITE_APPWRITE_AVAILABLE:
    _logger.info("appwrite adapter configured")
else:
    _logger.debug("appwrite adapter not configured")
