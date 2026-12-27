"""DROID-SLAM integration for OKTIMAS.

DROID-SLAM (unverified) [165] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/princeton-vl/DROID-SLAM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DROID_SLAM_URL',)
_DROID_SLAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DROID_SLAM_ENDPOINT = _val
        break
_DROID_SLAM_AVAILABLE = bool(_DROID_SLAM_ENDPOINT)
_DROID_SLAM_IMPORT_ERROR = None if _DROID_SLAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DROID-SLAM adapter"
)


_logger = logging.getLogger("oktimas.droid_slam")


def is_droid_slam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DROID_SLAM_AVAILABLE


def droid_slam_memory_add(text: str, namespace: str = "droid_slam") -> str:
    """Store a note in the OKTIMAS memory layer under the DROID-SLAM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def droid_slam_memory_search(query: str, namespace: str = "droid_slam", k: int = 3) -> list:
    """Search OKTIMAS memory for DROID-SLAM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def droid_slam_get_info() -> dict:
    """Return DROID-SLAM integration info for discovery/registry."""
    return {
        "name": "DROID-SLAM",
        "repo": "https://github.com/princeton-vl/DROID-SLAM",
        "license": "unverified",
        "kind": "adapter",
        "available": _DROID_SLAM_AVAILABLE,
        "load_error": _DROID_SLAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_droid_slam_available",
            "droid_slam_memory_add",
            "droid_slam_memory_search",
        ],
    }


__all__ = [
    "is_droid_slam_available",
    "droid_slam_memory_add",
    "droid_slam_memory_search",
    "droid_slam_get_info",
]

if _DROID_SLAM_AVAILABLE:
    _logger.info("DROID-SLAM adapter configured")
else:
    _logger.debug("DROID-SLAM adapter not configured")
