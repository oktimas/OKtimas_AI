"""Qwen-Image integration for OKTIMAS.

Qwen-Image (unverified) [568] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QwenLM/Qwen-Image

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QWEN_IMAGE_URL',)
_QWEN_IMAGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWEN_IMAGE_ENDPOINT = _val
        break
_QWEN_IMAGE_AVAILABLE = bool(_QWEN_IMAGE_ENDPOINT)
_QWEN_IMAGE_IMPORT_ERROR = None if _QWEN_IMAGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qwen-Image adapter"
)


_logger = logging.getLogger("oktimas.qwen_image")


def is_qwen_image_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWEN_IMAGE_AVAILABLE


def qwen_image_memory_add(text: str, namespace: str = "qwen_image") -> str:
    """Store a note in the OKTIMAS memory layer under the Qwen-Image namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwen_image_memory_search(query: str, namespace: str = "qwen_image", k: int = 3) -> list:
    """Search OKTIMAS memory for Qwen-Image notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwen_image_get_info() -> dict:
    """Return Qwen-Image integration info for discovery/registry."""
    return {
        "name": "Qwen-Image",
        "repo": "https://github.com/QwenLM/Qwen-Image",
        "license": "unverified",
        "kind": "adapter",
        "available": _QWEN_IMAGE_AVAILABLE,
        "load_error": _QWEN_IMAGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwen_image_available",
            "qwen_image_memory_add",
            "qwen_image_memory_search",
        ],
    }


__all__ = [
    "is_qwen_image_available",
    "qwen_image_memory_add",
    "qwen_image_memory_search",
    "qwen_image_get_info",
]

if _QWEN_IMAGE_AVAILABLE:
    _logger.info("Qwen-Image adapter configured")
else:
    _logger.debug("Qwen-Image adapter not configured")
