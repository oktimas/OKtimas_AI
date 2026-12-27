"""AndroidLab integration for OKTIMAS.

AndroidLab (unverified) [22] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/THUDM/Android-Lab

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANDROIDLAB_URL',)
_ANDROIDLAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANDROIDLAB_ENDPOINT = _val
        break
_ANDROIDLAB_AVAILABLE = bool(_ANDROIDLAB_ENDPOINT)
_ANDROIDLAB_IMPORT_ERROR = None if _ANDROIDLAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AndroidLab adapter"
)


_logger = logging.getLogger("oktimas.androidlab")


def is_androidlab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANDROIDLAB_AVAILABLE


def androidlab_memory_add(text: str, namespace: str = "androidlab") -> str:
    """Store a note in the OKTIMAS memory layer under the AndroidLab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def androidlab_memory_search(query: str, namespace: str = "androidlab", k: int = 3) -> list:
    """Search OKTIMAS memory for AndroidLab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def androidlab_get_info() -> dict:
    """Return AndroidLab integration info for discovery/registry."""
    return {
        "name": "AndroidLab",
        "repo": "https://github.com/THUDM/Android-Lab",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANDROIDLAB_AVAILABLE,
        "load_error": _ANDROIDLAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_androidlab_available",
            "androidlab_memory_add",
            "androidlab_memory_search",
        ],
    }


__all__ = [
    "is_androidlab_available",
    "androidlab_memory_add",
    "androidlab_memory_search",
    "androidlab_get_info",
]

if _ANDROIDLAB_AVAILABLE:
    _logger.info("AndroidLab adapter configured")
else:
    _logger.debug("AndroidLab adapter not configured")
