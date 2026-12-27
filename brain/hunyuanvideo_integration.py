"""HunyuanVideo integration for OKTIMAS.

HunyuanVideo (unverified) [917] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Tencent-Hunyuan/HunyuanVideo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HUNYUANVIDEO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUNYUANVIDEO_ENDPOINT = _val
        break
_HUNYUANVIDEO_AVAILABLE = bool(_HUNYUANVIDEO_ENDPOINT)
_HUNYUANVIDEO_IMPORT_ERROR = None if _HUNYUANVIDEO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HunyuanVideo adapter"
)


_logger = logging.getLogger("oktimas.hunyuanvideo")


def is_hunyuanvideo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUNYUANVIDEO_AVAILABLE


def hunyuanvideo_memory_add(text: str, namespace: str = "hunyuanvideo") -> str:
    """Store a note in the OKTIMAS memory layer under the HunyuanVideo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hunyuanvideo_memory_search(query: str, namespace: str = "hunyuanvideo", k: int = 3) -> list:
    """Search OKTIMAS memory for HunyuanVideo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hunyuanvideo_get_info() -> dict:
    """Return HunyuanVideo integration info for discovery/registry."""
    return {
        "name": "HunyuanVideo",
        "repo": "https://github.com/Tencent-Hunyuan/HunyuanVideo",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUNYUANVIDEO_AVAILABLE,
        "load_error": _HUNYUANVIDEO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hunyuanvideo_available",
            "hunyuanvideo_memory_add",
            "hunyuanvideo_memory_search",
        ],
    }


__all__ = [
    "is_hunyuanvideo_available",
    "hunyuanvideo_memory_add",
    "hunyuanvideo_memory_search",
    "hunyuanvideo_get_info",
]

if _HUNYUANVIDEO_AVAILABLE:
    _logger.info("HunyuanVideo adapter configured")
else:
    _logger.debug("HunyuanVideo adapter not configured")
