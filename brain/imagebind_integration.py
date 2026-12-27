"""ImageBind integration for OKTIMAS.

ImageBind (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/imagebind

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IMAGEBIND_URL',)
_IMAGEBIND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IMAGEBIND_ENDPOINT = _val
        break
_IMAGEBIND_AVAILABLE = bool(_IMAGEBIND_ENDPOINT)
_IMAGEBIND_IMPORT_ERROR = None if _IMAGEBIND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ImageBind adapter"
)


_logger = logging.getLogger("oktimas.imagebind")


def is_imagebind_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IMAGEBIND_AVAILABLE


def imagebind_memory_add(text: str, namespace: str = "imagebind") -> str:
    """Store a note in the OKTIMAS memory layer under the ImageBind namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def imagebind_memory_search(query: str, namespace: str = "imagebind", k: int = 3) -> list:
    """Search OKTIMAS memory for ImageBind notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def imagebind_get_info() -> dict:
    """Return ImageBind integration info for discovery/registry."""
    return {
        "name": "ImageBind",
        "repo": "https://github.com/facebookresearch/imagebind",
        "license": "unverified",
        "kind": "adapter",
        "available": _IMAGEBIND_AVAILABLE,
        "load_error": _IMAGEBIND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_imagebind_available",
            "imagebind_memory_add",
            "imagebind_memory_search",
        ],
    }


__all__ = [
    "is_imagebind_available",
    "imagebind_memory_add",
    "imagebind_memory_search",
    "imagebind_get_info",
]

if _IMAGEBIND_AVAILABLE:
    _logger.info("ImageBind adapter configured")
else:
    _logger.debug("ImageBind adapter not configured")
