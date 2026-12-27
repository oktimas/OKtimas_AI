"""coopcycle/coopcycle-app integration for OKTIMAS.

coopcycle/coopcycle-app (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coopcycle/coopcycle-app

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COOPCYCLE_COOPCYCLE_APP_URL',)
_COOPCYCLE_COOPCYCLE_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COOPCYCLE_COOPCYCLE_APP_ENDPOINT = _val
        break
_COOPCYCLE_COOPCYCLE_APP_AVAILABLE = bool(_COOPCYCLE_COOPCYCLE_APP_ENDPOINT)
_COOPCYCLE_COOPCYCLE_APP_IMPORT_ERROR = None if _COOPCYCLE_COOPCYCLE_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the coopcycle/coopcycle-app adapter"
)


_logger = logging.getLogger("oktimas.coopcycle_coopcycle_app")


def is_coopcycle_coopcycle_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COOPCYCLE_COOPCYCLE_APP_AVAILABLE


def coopcycle_coopcycle_app_memory_add(text: str, namespace: str = "coopcycle_coopcycle_app") -> str:
    """Store a note in the OKTIMAS memory layer under the coopcycle/coopcycle-app namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coopcycle_coopcycle_app_memory_search(query: str, namespace: str = "coopcycle_coopcycle_app", k: int = 3) -> list:
    """Search OKTIMAS memory for coopcycle/coopcycle-app notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coopcycle_coopcycle_app_get_info() -> dict:
    """Return coopcycle/coopcycle-app integration info for discovery/registry."""
    return {
        "name": "coopcycle/coopcycle-app",
        "repo": "https://github.com/coopcycle/coopcycle-app",
        "license": "unverified",
        "kind": "adapter",
        "available": _COOPCYCLE_COOPCYCLE_APP_AVAILABLE,
        "load_error": _COOPCYCLE_COOPCYCLE_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coopcycle_coopcycle_app_available",
            "coopcycle_coopcycle_app_memory_add",
            "coopcycle_coopcycle_app_memory_search",
        ],
    }


__all__ = [
    "is_coopcycle_coopcycle_app_available",
    "coopcycle_coopcycle_app_memory_add",
    "coopcycle_coopcycle_app_memory_search",
    "coopcycle_coopcycle_app_get_info",
]

if _COOPCYCLE_COOPCYCLE_APP_AVAILABLE:
    _logger.info("coopcycle/coopcycle-app adapter configured")
else:
    _logger.debug("coopcycle/coopcycle-app adapter not configured")
