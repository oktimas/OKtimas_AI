"""app-store-screenshots integration for OKTIMAS.

app-store-screenshots (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/parthjadhav/app-store-screenshots

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APP_STORE_SCREENSHOTS_URL',)
_APP_STORE_SCREENSHOTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APP_STORE_SCREENSHOTS_ENDPOINT = _val
        break
_APP_STORE_SCREENSHOTS_AVAILABLE = bool(_APP_STORE_SCREENSHOTS_ENDPOINT)
_APP_STORE_SCREENSHOTS_IMPORT_ERROR = None if _APP_STORE_SCREENSHOTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the app-store-screenshots adapter"
)


_logger = logging.getLogger("oktimas.app_store_screenshots")


def is_app_store_screenshots_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APP_STORE_SCREENSHOTS_AVAILABLE


def app_store_screenshots_memory_add(text: str, namespace: str = "app_store_screenshots") -> str:
    """Store a note in the OKTIMAS memory layer under the app-store-screenshots namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def app_store_screenshots_memory_search(query: str, namespace: str = "app_store_screenshots", k: int = 3) -> list:
    """Search OKTIMAS memory for app-store-screenshots notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def app_store_screenshots_get_info() -> dict:
    """Return app-store-screenshots integration info for discovery/registry."""
    return {
        "name": "app-store-screenshots",
        "repo": "https://github.com/parthjadhav/app-store-screenshots",
        "license": "unverified",
        "kind": "adapter",
        "available": _APP_STORE_SCREENSHOTS_AVAILABLE,
        "load_error": _APP_STORE_SCREENSHOTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_app_store_screenshots_available",
            "app_store_screenshots_memory_add",
            "app_store_screenshots_memory_search",
        ],
    }


__all__ = [
    "is_app_store_screenshots_available",
    "app_store_screenshots_memory_add",
    "app_store_screenshots_memory_search",
    "app_store_screenshots_get_info",
]

if _APP_STORE_SCREENSHOTS_AVAILABLE:
    _logger.info("app-store-screenshots adapter configured")
else:
    _logger.debug("app-store-screenshots adapter not configured")
