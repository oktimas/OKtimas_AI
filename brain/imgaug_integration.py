"""imgaug integration for OKTIMAS.

imgaug (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aleju/imgaug

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IMGAUG_URL',)
_IMGAUG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IMGAUG_ENDPOINT = _val
        break
_IMGAUG_AVAILABLE = bool(_IMGAUG_ENDPOINT)
_IMGAUG_IMPORT_ERROR = None if _IMGAUG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the imgaug adapter"
)


_logger = logging.getLogger("oktimas.imgaug")


def is_imgaug_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IMGAUG_AVAILABLE


def imgaug_memory_add(text: str, namespace: str = "imgaug") -> str:
    """Store a note in the OKTIMAS memory layer under the imgaug namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def imgaug_memory_search(query: str, namespace: str = "imgaug", k: int = 3) -> list:
    """Search OKTIMAS memory for imgaug notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def imgaug_get_info() -> dict:
    """Return imgaug integration info for discovery/registry."""
    return {
        "name": "imgaug",
        "repo": "https://github.com/aleju/imgaug",
        "license": "unverified",
        "kind": "adapter",
        "available": _IMGAUG_AVAILABLE,
        "load_error": _IMGAUG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_imgaug_available",
            "imgaug_memory_add",
            "imgaug_memory_search",
        ],
    }


__all__ = [
    "is_imgaug_available",
    "imgaug_memory_add",
    "imgaug_memory_search",
    "imgaug_get_info",
]

if _IMGAUG_AVAILABLE:
    _logger.info("imgaug adapter configured")
else:
    _logger.debug("imgaug adapter not configured")
