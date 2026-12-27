"""img2threejs integration for OKTIMAS.

img2threejs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/img2threejs/img2threejs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IMG2THREEJS_URL',)
_IMG2THREEJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IMG2THREEJS_ENDPOINT = _val
        break
_IMG2THREEJS_AVAILABLE = bool(_IMG2THREEJS_ENDPOINT)
_IMG2THREEJS_IMPORT_ERROR = None if _IMG2THREEJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the img2threejs adapter"
)


_logger = logging.getLogger("oktimas.img2threejs")


def is_img2threejs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IMG2THREEJS_AVAILABLE


def img2threejs_memory_add(text: str, namespace: str = "img2threejs") -> str:
    """Store a note in the OKTIMAS memory layer under the img2threejs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def img2threejs_memory_search(query: str, namespace: str = "img2threejs", k: int = 3) -> list:
    """Search OKTIMAS memory for img2threejs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def img2threejs_get_info() -> dict:
    """Return img2threejs integration info for discovery/registry."""
    return {
        "name": "img2threejs",
        "repo": "https://github.com/img2threejs/img2threejs",
        "license": "unverified",
        "kind": "adapter",
        "available": _IMG2THREEJS_AVAILABLE,
        "load_error": _IMG2THREEJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_img2threejs_available",
            "img2threejs_memory_add",
            "img2threejs_memory_search",
        ],
    }


__all__ = [
    "is_img2threejs_available",
    "img2threejs_memory_add",
    "img2threejs_memory_search",
    "img2threejs_get_info",
]

if _IMG2THREEJS_AVAILABLE:
    _logger.info("img2threejs adapter configured")
else:
    _logger.debug("img2threejs adapter not configured")
