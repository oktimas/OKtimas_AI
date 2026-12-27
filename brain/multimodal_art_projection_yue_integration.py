"""YuE integration for OKTIMAS.

YuE (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/multimodal-art-projection/yue

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MULTIMODAL_ART_PROJECTION_YUE_URL',)
_MULTIMODAL_ART_PROJECTION_YUE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MULTIMODAL_ART_PROJECTION_YUE_ENDPOINT = _val
        break
_MULTIMODAL_ART_PROJECTION_YUE_AVAILABLE = bool(_MULTIMODAL_ART_PROJECTION_YUE_ENDPOINT)
_MULTIMODAL_ART_PROJECTION_YUE_IMPORT_ERROR = None if _MULTIMODAL_ART_PROJECTION_YUE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the YuE adapter"
)


_logger = logging.getLogger("oktimas.multimodal_art_projection_yue")


def is_multimodal_art_projection_yue_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MULTIMODAL_ART_PROJECTION_YUE_AVAILABLE


def multimodal_art_projection_yue_memory_add(text: str, namespace: str = "multimodal_art_projection_yue") -> str:
    """Store a note in the OKTIMAS memory layer under the YuE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def multimodal_art_projection_yue_memory_search(query: str, namespace: str = "multimodal_art_projection_yue", k: int = 3) -> list:
    """Search OKTIMAS memory for YuE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def multimodal_art_projection_yue_get_info() -> dict:
    """Return YuE integration info for discovery/registry."""
    return {
        "name": "YuE",
        "repo": "https://github.com/multimodal-art-projection/yue",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _MULTIMODAL_ART_PROJECTION_YUE_AVAILABLE,
        "load_error": _MULTIMODAL_ART_PROJECTION_YUE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_multimodal_art_projection_yue_available",
            "multimodal_art_projection_yue_memory_add",
            "multimodal_art_projection_yue_memory_search",
        ],
    }


__all__ = [
    "is_multimodal_art_projection_yue_available",
    "multimodal_art_projection_yue_memory_add",
    "multimodal_art_projection_yue_memory_search",
    "multimodal_art_projection_yue_get_info",
]

if _MULTIMODAL_ART_PROJECTION_YUE_AVAILABLE:
    _logger.info("YuE adapter configured")
else:
    _logger.debug("YuE adapter not configured")
