"""AndroidWorld integration for OKTIMAS.

AndroidWorld (Apache-2.0) [B201] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-research/android_world

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANDROID_WORLD_DIR',)
_ANDROID_WORLD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANDROID_WORLD_ENDPOINT = _val
        break
_ANDROID_WORLD_AVAILABLE = bool(_ANDROID_WORLD_ENDPOINT)
_ANDROID_WORLD_IMPORT_ERROR = None if _ANDROID_WORLD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AndroidWorld adapter"
)


_logger = logging.getLogger("oktimas.android_world")


def is_android_world_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANDROID_WORLD_AVAILABLE


def android_world_memory_add(text: str, namespace: str = "android_world") -> str:
    """Store a note in the OKTIMAS memory layer under the AndroidWorld namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def android_world_memory_search(query: str, namespace: str = "android_world", k: int = 3) -> list:
    """Search OKTIMAS memory for AndroidWorld notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def android_world_get_info() -> dict:
    """Return AndroidWorld integration info for discovery/registry."""
    return {
        "name": "AndroidWorld",
        "repo": "https://github.com/google-research/android_world",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ANDROID_WORLD_AVAILABLE,
        "load_error": _ANDROID_WORLD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_android_world_available",
            "android_world_memory_add",
            "android_world_memory_search",
        ],
    }


__all__ = [
    "is_android_world_available",
    "android_world_memory_add",
    "android_world_memory_search",
    "android_world_get_info",
]

if _ANDROID_WORLD_AVAILABLE:
    _logger.info("AndroidWorld adapter configured")
else:
    _logger.debug("AndroidWorld adapter not configured")
