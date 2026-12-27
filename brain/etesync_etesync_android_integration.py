"""etesync/etesync-android integration for OKTIMAS.

etesync/etesync-android (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/etesync/etesync-android

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ETESYNC_ETESYNC_ANDROID_URL',)
_ETESYNC_ETESYNC_ANDROID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ETESYNC_ETESYNC_ANDROID_ENDPOINT = _val
        break
_ETESYNC_ETESYNC_ANDROID_AVAILABLE = bool(_ETESYNC_ETESYNC_ANDROID_ENDPOINT)
_ETESYNC_ETESYNC_ANDROID_IMPORT_ERROR = None if _ETESYNC_ETESYNC_ANDROID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the etesync/etesync-android adapter"
)


_logger = logging.getLogger("oktimas.etesync_etesync_android")


def is_etesync_etesync_android_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ETESYNC_ETESYNC_ANDROID_AVAILABLE


def etesync_etesync_android_memory_add(text: str, namespace: str = "etesync_etesync_android") -> str:
    """Store a note in the OKTIMAS memory layer under the etesync/etesync-android namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def etesync_etesync_android_memory_search(query: str, namespace: str = "etesync_etesync_android", k: int = 3) -> list:
    """Search OKTIMAS memory for etesync/etesync-android notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def etesync_etesync_android_get_info() -> dict:
    """Return etesync/etesync-android integration info for discovery/registry."""
    return {
        "name": "etesync/etesync-android",
        "repo": "https://github.com/etesync/etesync-android",
        "license": "unverified",
        "kind": "adapter",
        "available": _ETESYNC_ETESYNC_ANDROID_AVAILABLE,
        "load_error": _ETESYNC_ETESYNC_ANDROID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_etesync_etesync_android_available",
            "etesync_etesync_android_memory_add",
            "etesync_etesync_android_memory_search",
        ],
    }


__all__ = [
    "is_etesync_etesync_android_available",
    "etesync_etesync_android_memory_add",
    "etesync_etesync_android_memory_search",
    "etesync_etesync_android_get_info",
]

if _ETESYNC_ETESYNC_ANDROID_AVAILABLE:
    _logger.info("etesync/etesync-android adapter configured")
else:
    _logger.debug("etesync/etesync-android adapter not configured")
