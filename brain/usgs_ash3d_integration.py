"""usgs/ash3d integration for OKTIMAS.

usgs/ash3d (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/usgs/ash3d

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('USGS_ASH3D_URL',)
_USGS_ASH3D_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _USGS_ASH3D_ENDPOINT = _val
        break
_USGS_ASH3D_AVAILABLE = bool(_USGS_ASH3D_ENDPOINT)
_USGS_ASH3D_IMPORT_ERROR = None if _USGS_ASH3D_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the usgs/ash3d adapter"
)


_logger = logging.getLogger("oktimas.usgs_ash3d")


def is_usgs_ash3d_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _USGS_ASH3D_AVAILABLE


def usgs_ash3d_memory_add(text: str, namespace: str = "usgs_ash3d") -> str:
    """Store a note in the OKTIMAS memory layer under the usgs/ash3d namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def usgs_ash3d_memory_search(query: str, namespace: str = "usgs_ash3d", k: int = 3) -> list:
    """Search OKTIMAS memory for usgs/ash3d notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def usgs_ash3d_get_info() -> dict:
    """Return usgs/ash3d integration info for discovery/registry."""
    return {
        "name": "usgs/ash3d",
        "repo": "https://github.com/usgs/ash3d",
        "license": "unverified",
        "kind": "adapter",
        "available": _USGS_ASH3D_AVAILABLE,
        "load_error": _USGS_ASH3D_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_usgs_ash3d_available",
            "usgs_ash3d_memory_add",
            "usgs_ash3d_memory_search",
        ],
    }


__all__ = [
    "is_usgs_ash3d_available",
    "usgs_ash3d_memory_add",
    "usgs_ash3d_memory_search",
    "usgs_ash3d_get_info",
]

if _USGS_ASH3D_AVAILABLE:
    _logger.info("usgs/ash3d adapter configured")
else:
    _logger.debug("usgs/ash3d adapter not configured")
