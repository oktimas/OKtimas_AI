"""ImageMagick integration for OKTIMAS.

ImageMagick (unverified) [926] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ImageMagick/ImageMagick

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_IMAGEMAGICK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IMAGEMAGICK_ENDPOINT = _val
        break
_IMAGEMAGICK_AVAILABLE = bool(_IMAGEMAGICK_ENDPOINT)
_IMAGEMAGICK_IMPORT_ERROR = None if _IMAGEMAGICK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ImageMagick adapter"
)


_logger = logging.getLogger("oktimas.imagemagick")


def is_imagemagick_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IMAGEMAGICK_AVAILABLE


def imagemagick_memory_add(text: str, namespace: str = "imagemagick") -> str:
    """Store a note in the OKTIMAS memory layer under the ImageMagick namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def imagemagick_memory_search(query: str, namespace: str = "imagemagick", k: int = 3) -> list:
    """Search OKTIMAS memory for ImageMagick notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def imagemagick_get_info() -> dict:
    """Return ImageMagick integration info for discovery/registry."""
    return {
        "name": "ImageMagick",
        "repo": "https://github.com/ImageMagick/ImageMagick",
        "license": "unverified",
        "kind": "adapter",
        "available": _IMAGEMAGICK_AVAILABLE,
        "load_error": _IMAGEMAGICK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_imagemagick_available",
            "imagemagick_memory_add",
            "imagemagick_memory_search",
        ],
    }


__all__ = [
    "is_imagemagick_available",
    "imagemagick_memory_add",
    "imagemagick_memory_search",
    "imagemagick_get_info",
]

if _IMAGEMAGICK_AVAILABLE:
    _logger.info("ImageMagick adapter configured")
else:
    _logger.debug("ImageMagick adapter not configured")
