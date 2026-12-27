"""Hugging Face Hub integration for OKTIMAS.

Hugging Face Hub (unverified) [418] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/huggingface_hub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUGGING_FACE_HUB_URL',)
_HUGGING_FACE_HUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUGGING_FACE_HUB_ENDPOINT = _val
        break
_HUGGING_FACE_HUB_AVAILABLE = bool(_HUGGING_FACE_HUB_ENDPOINT)
_HUGGING_FACE_HUB_IMPORT_ERROR = None if _HUGGING_FACE_HUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hugging Face Hub adapter"
)


_logger = logging.getLogger("oktimas.hugging_face_hub")


def is_hugging_face_hub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUGGING_FACE_HUB_AVAILABLE


def hugging_face_hub_memory_add(text: str, namespace: str = "hugging_face_hub") -> str:
    """Store a note in the OKTIMAS memory layer under the Hugging Face Hub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hugging_face_hub_memory_search(query: str, namespace: str = "hugging_face_hub", k: int = 3) -> list:
    """Search OKTIMAS memory for Hugging Face Hub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hugging_face_hub_get_info() -> dict:
    """Return Hugging Face Hub integration info for discovery/registry."""
    return {
        "name": "Hugging Face Hub",
        "repo": "https://github.com/huggingface/huggingface_hub",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUGGING_FACE_HUB_AVAILABLE,
        "load_error": _HUGGING_FACE_HUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hugging_face_hub_available",
            "hugging_face_hub_memory_add",
            "hugging_face_hub_memory_search",
        ],
    }


__all__ = [
    "is_hugging_face_hub_available",
    "hugging_face_hub_memory_add",
    "hugging_face_hub_memory_search",
    "hugging_face_hub_get_info",
]

if _HUGGING_FACE_HUB_AVAILABLE:
    _logger.info("Hugging Face Hub adapter configured")
else:
    _logger.debug("Hugging Face Hub adapter not configured")
