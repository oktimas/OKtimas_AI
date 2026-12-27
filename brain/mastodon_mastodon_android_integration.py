"""mastodon/mastodon-android integration for OKTIMAS.

mastodon/mastodon-android (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mastodon/mastodon-android

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MASTODON_MASTODON_ANDROID_URL',)
_MASTODON_MASTODON_ANDROID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MASTODON_MASTODON_ANDROID_ENDPOINT = _val
        break
_MASTODON_MASTODON_ANDROID_AVAILABLE = bool(_MASTODON_MASTODON_ANDROID_ENDPOINT)
_MASTODON_MASTODON_ANDROID_IMPORT_ERROR = None if _MASTODON_MASTODON_ANDROID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mastodon/mastodon-android adapter"
)


_logger = logging.getLogger("oktimas.mastodon_mastodon_android")


def is_mastodon_mastodon_android_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MASTODON_MASTODON_ANDROID_AVAILABLE


def mastodon_mastodon_android_memory_add(text: str, namespace: str = "mastodon_mastodon_android") -> str:
    """Store a note in the OKTIMAS memory layer under the mastodon/mastodon-android namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mastodon_mastodon_android_memory_search(query: str, namespace: str = "mastodon_mastodon_android", k: int = 3) -> list:
    """Search OKTIMAS memory for mastodon/mastodon-android notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mastodon_mastodon_android_get_info() -> dict:
    """Return mastodon/mastodon-android integration info for discovery/registry."""
    return {
        "name": "mastodon/mastodon-android",
        "repo": "https://github.com/mastodon/mastodon-android",
        "license": "unverified",
        "kind": "adapter",
        "available": _MASTODON_MASTODON_ANDROID_AVAILABLE,
        "load_error": _MASTODON_MASTODON_ANDROID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mastodon_mastodon_android_available",
            "mastodon_mastodon_android_memory_add",
            "mastodon_mastodon_android_memory_search",
        ],
    }


__all__ = [
    "is_mastodon_mastodon_android_available",
    "mastodon_mastodon_android_memory_add",
    "mastodon_mastodon_android_memory_search",
    "mastodon_mastodon_android_get_info",
]

if _MASTODON_MASTODON_ANDROID_AVAILABLE:
    _logger.info("mastodon/mastodon-android adapter configured")
else:
    _logger.debug("mastodon/mastodon-android adapter not configured")
