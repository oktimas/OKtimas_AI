"""Hunyuan3D-2 integration for OKTIMAS.

Hunyuan3D-2 (unverified) [576] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Tencent-Hunyuan/Hunyuan3D-2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUNYUAN3D_2_URL',)
_HUNYUAN3D_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUNYUAN3D_2_ENDPOINT = _val
        break
_HUNYUAN3D_2_AVAILABLE = bool(_HUNYUAN3D_2_ENDPOINT)
_HUNYUAN3D_2_IMPORT_ERROR = None if _HUNYUAN3D_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hunyuan3D-2 adapter"
)


_logger = logging.getLogger("oktimas.hunyuan3d_2")


def is_hunyuan3d_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUNYUAN3D_2_AVAILABLE


def hunyuan3d_2_memory_add(text: str, namespace: str = "hunyuan3d_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Hunyuan3D-2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hunyuan3d_2_memory_search(query: str, namespace: str = "hunyuan3d_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Hunyuan3D-2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hunyuan3d_2_get_info() -> dict:
    """Return Hunyuan3D-2 integration info for discovery/registry."""
    return {
        "name": "Hunyuan3D-2",
        "repo": "https://github.com/Tencent-Hunyuan/Hunyuan3D-2",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUNYUAN3D_2_AVAILABLE,
        "load_error": _HUNYUAN3D_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hunyuan3d_2_available",
            "hunyuan3d_2_memory_add",
            "hunyuan3d_2_memory_search",
        ],
    }


__all__ = [
    "is_hunyuan3d_2_available",
    "hunyuan3d_2_memory_add",
    "hunyuan3d_2_memory_search",
    "hunyuan3d_2_get_info",
]

if _HUNYUAN3D_2_AVAILABLE:
    _logger.info("Hunyuan3D-2 adapter configured")
else:
    _logger.debug("Hunyuan3D-2 adapter not configured")
