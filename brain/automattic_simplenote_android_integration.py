"""Automattic/simplenote-android integration for OKTIMAS.

Automattic/simplenote-android (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Automattic/simplenote-android

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOMATTIC_SIMPLENOTE_ANDROID_URL',)
_AUTOMATTIC_SIMPLENOTE_ANDROID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOMATTIC_SIMPLENOTE_ANDROID_ENDPOINT = _val
        break
_AUTOMATTIC_SIMPLENOTE_ANDROID_AVAILABLE = bool(_AUTOMATTIC_SIMPLENOTE_ANDROID_ENDPOINT)
_AUTOMATTIC_SIMPLENOTE_ANDROID_IMPORT_ERROR = None if _AUTOMATTIC_SIMPLENOTE_ANDROID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Automattic/simplenote-android adapter"
)


_logger = logging.getLogger("oktimas.automattic_simplenote_android")


def is_automattic_simplenote_android_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOMATTIC_SIMPLENOTE_ANDROID_AVAILABLE


def automattic_simplenote_android_memory_add(text: str, namespace: str = "automattic_simplenote_android") -> str:
    """Store a note in the OKTIMAS memory layer under the Automattic/simplenote-android namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def automattic_simplenote_android_memory_search(query: str, namespace: str = "automattic_simplenote_android", k: int = 3) -> list:
    """Search OKTIMAS memory for Automattic/simplenote-android notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def automattic_simplenote_android_get_info() -> dict:
    """Return Automattic/simplenote-android integration info for discovery/registry."""
    return {
        "name": "Automattic/simplenote-android",
        "repo": "https://github.com/Automattic/simplenote-android",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOMATTIC_SIMPLENOTE_ANDROID_AVAILABLE,
        "load_error": _AUTOMATTIC_SIMPLENOTE_ANDROID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_automattic_simplenote_android_available",
            "automattic_simplenote_android_memory_add",
            "automattic_simplenote_android_memory_search",
        ],
    }


__all__ = [
    "is_automattic_simplenote_android_available",
    "automattic_simplenote_android_memory_add",
    "automattic_simplenote_android_memory_search",
    "automattic_simplenote_android_get_info",
]

if _AUTOMATTIC_SIMPLENOTE_ANDROID_AVAILABLE:
    _logger.info("Automattic/simplenote-android adapter configured")
else:
    _logger.debug("Automattic/simplenote-android adapter not configured")
