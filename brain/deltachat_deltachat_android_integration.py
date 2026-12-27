"""deltachat/deltachat-android integration for OKTIMAS.

deltachat/deltachat-android (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deltachat/deltachat-android

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DELTACHAT_DELTACHAT_ANDROID_URL',)
_DELTACHAT_DELTACHAT_ANDROID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DELTACHAT_DELTACHAT_ANDROID_ENDPOINT = _val
        break
_DELTACHAT_DELTACHAT_ANDROID_AVAILABLE = bool(_DELTACHAT_DELTACHAT_ANDROID_ENDPOINT)
_DELTACHAT_DELTACHAT_ANDROID_IMPORT_ERROR = None if _DELTACHAT_DELTACHAT_ANDROID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deltachat/deltachat-android adapter"
)


_logger = logging.getLogger("oktimas.deltachat_deltachat_android")


def is_deltachat_deltachat_android_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DELTACHAT_DELTACHAT_ANDROID_AVAILABLE


def deltachat_deltachat_android_memory_add(text: str, namespace: str = "deltachat_deltachat_android") -> str:
    """Store a note in the OKTIMAS memory layer under the deltachat/deltachat-android namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deltachat_deltachat_android_memory_search(query: str, namespace: str = "deltachat_deltachat_android", k: int = 3) -> list:
    """Search OKTIMAS memory for deltachat/deltachat-android notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deltachat_deltachat_android_get_info() -> dict:
    """Return deltachat/deltachat-android integration info for discovery/registry."""
    return {
        "name": "deltachat/deltachat-android",
        "repo": "https://github.com/deltachat/deltachat-android",
        "license": "unverified",
        "kind": "adapter",
        "available": _DELTACHAT_DELTACHAT_ANDROID_AVAILABLE,
        "load_error": _DELTACHAT_DELTACHAT_ANDROID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deltachat_deltachat_android_available",
            "deltachat_deltachat_android_memory_add",
            "deltachat_deltachat_android_memory_search",
        ],
    }


__all__ = [
    "is_deltachat_deltachat_android_available",
    "deltachat_deltachat_android_memory_add",
    "deltachat_deltachat_android_memory_search",
    "deltachat_deltachat_android_get_info",
]

if _DELTACHAT_DELTACHAT_ANDROID_AVAILABLE:
    _logger.info("deltachat/deltachat-android adapter configured")
else:
    _logger.debug("deltachat/deltachat-android adapter not configured")
