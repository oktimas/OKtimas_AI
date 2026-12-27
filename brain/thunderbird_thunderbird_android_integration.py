"""thunderbird/thunderbird-android integration for OKTIMAS.

thunderbird/thunderbird-android (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thunderbird/thunderbird-android

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THUNDERBIRD_THUNDERBIRD_ANDROID_URL',)
_THUNDERBIRD_THUNDERBIRD_ANDROID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THUNDERBIRD_THUNDERBIRD_ANDROID_ENDPOINT = _val
        break
_THUNDERBIRD_THUNDERBIRD_ANDROID_AVAILABLE = bool(_THUNDERBIRD_THUNDERBIRD_ANDROID_ENDPOINT)
_THUNDERBIRD_THUNDERBIRD_ANDROID_IMPORT_ERROR = None if _THUNDERBIRD_THUNDERBIRD_ANDROID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the thunderbird/thunderbird-android adapter"
)


_logger = logging.getLogger("oktimas.thunderbird_thunderbird_android")


def is_thunderbird_thunderbird_android_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THUNDERBIRD_THUNDERBIRD_ANDROID_AVAILABLE


def thunderbird_thunderbird_android_memory_add(text: str, namespace: str = "thunderbird_thunderbird_android") -> str:
    """Store a note in the OKTIMAS memory layer under the thunderbird/thunderbird-android namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thunderbird_thunderbird_android_memory_search(query: str, namespace: str = "thunderbird_thunderbird_android", k: int = 3) -> list:
    """Search OKTIMAS memory for thunderbird/thunderbird-android notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thunderbird_thunderbird_android_get_info() -> dict:
    """Return thunderbird/thunderbird-android integration info for discovery/registry."""
    return {
        "name": "thunderbird/thunderbird-android",
        "repo": "https://github.com/thunderbird/thunderbird-android",
        "license": "unverified",
        "kind": "adapter",
        "available": _THUNDERBIRD_THUNDERBIRD_ANDROID_AVAILABLE,
        "load_error": _THUNDERBIRD_THUNDERBIRD_ANDROID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thunderbird_thunderbird_android_available",
            "thunderbird_thunderbird_android_memory_add",
            "thunderbird_thunderbird_android_memory_search",
        ],
    }


__all__ = [
    "is_thunderbird_thunderbird_android_available",
    "thunderbird_thunderbird_android_memory_add",
    "thunderbird_thunderbird_android_memory_search",
    "thunderbird_thunderbird_android_get_info",
]

if _THUNDERBIRD_THUNDERBIRD_ANDROID_AVAILABLE:
    _logger.info("thunderbird/thunderbird-android adapter configured")
else:
    _logger.debug("thunderbird/thunderbird-android adapter not configured")
