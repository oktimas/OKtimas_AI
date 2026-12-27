"""dhis2/dhis2-android-capture-app integration for OKTIMAS.

dhis2/dhis2-android-capture-app (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dhis2/dhis2-android-capture-app

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DHIS2_DHIS2_ANDROID_CAPTURE_APP_URL',)
_DHIS2_DHIS2_ANDROID_CAPTURE_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DHIS2_DHIS2_ANDROID_CAPTURE_APP_ENDPOINT = _val
        break
_DHIS2_DHIS2_ANDROID_CAPTURE_APP_AVAILABLE = bool(_DHIS2_DHIS2_ANDROID_CAPTURE_APP_ENDPOINT)
_DHIS2_DHIS2_ANDROID_CAPTURE_APP_IMPORT_ERROR = None if _DHIS2_DHIS2_ANDROID_CAPTURE_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dhis2/dhis2-android-capture-app adapter"
)


_logger = logging.getLogger("oktimas.dhis2_dhis2_android_capture_app")


def is_dhis2_dhis2_android_capture_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DHIS2_DHIS2_ANDROID_CAPTURE_APP_AVAILABLE


def dhis2_dhis2_android_capture_app_memory_add(text: str, namespace: str = "dhis2_dhis2_android_capture_app") -> str:
    """Store a note in the OKTIMAS memory layer under the dhis2/dhis2-android-capture-app namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dhis2_dhis2_android_capture_app_memory_search(query: str, namespace: str = "dhis2_dhis2_android_capture_app", k: int = 3) -> list:
    """Search OKTIMAS memory for dhis2/dhis2-android-capture-app notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dhis2_dhis2_android_capture_app_get_info() -> dict:
    """Return dhis2/dhis2-android-capture-app integration info for discovery/registry."""
    return {
        "name": "dhis2/dhis2-android-capture-app",
        "repo": "https://github.com/dhis2/dhis2-android-capture-app",
        "license": "unverified",
        "kind": "adapter",
        "available": _DHIS2_DHIS2_ANDROID_CAPTURE_APP_AVAILABLE,
        "load_error": _DHIS2_DHIS2_ANDROID_CAPTURE_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dhis2_dhis2_android_capture_app_available",
            "dhis2_dhis2_android_capture_app_memory_add",
            "dhis2_dhis2_android_capture_app_memory_search",
        ],
    }


__all__ = [
    "is_dhis2_dhis2_android_capture_app_available",
    "dhis2_dhis2_android_capture_app_memory_add",
    "dhis2_dhis2_android_capture_app_memory_search",
    "dhis2_dhis2_android_capture_app_get_info",
]

if _DHIS2_DHIS2_ANDROID_CAPTURE_APP_AVAILABLE:
    _logger.info("dhis2/dhis2-android-capture-app adapter configured")
else:
    _logger.debug("dhis2/dhis2-android-capture-app adapter not configured")
