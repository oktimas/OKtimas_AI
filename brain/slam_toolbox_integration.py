"""SLAM Toolbox integration for OKTIMAS.

SLAM Toolbox (unverified) [169] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SteveMacenski/slam_toolbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SLAM_TOOLBOX_URL',)
_SLAM_TOOLBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SLAM_TOOLBOX_ENDPOINT = _val
        break
_SLAM_TOOLBOX_AVAILABLE = bool(_SLAM_TOOLBOX_ENDPOINT)
_SLAM_TOOLBOX_IMPORT_ERROR = None if _SLAM_TOOLBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SLAM Toolbox adapter"
)


_logger = logging.getLogger("oktimas.slam_toolbox")


def is_slam_toolbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SLAM_TOOLBOX_AVAILABLE


def slam_toolbox_memory_add(text: str, namespace: str = "slam_toolbox") -> str:
    """Store a note in the OKTIMAS memory layer under the SLAM Toolbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def slam_toolbox_memory_search(query: str, namespace: str = "slam_toolbox", k: int = 3) -> list:
    """Search OKTIMAS memory for SLAM Toolbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def slam_toolbox_get_info() -> dict:
    """Return SLAM Toolbox integration info for discovery/registry."""
    return {
        "name": "SLAM Toolbox",
        "repo": "https://github.com/SteveMacenski/slam_toolbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _SLAM_TOOLBOX_AVAILABLE,
        "load_error": _SLAM_TOOLBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_slam_toolbox_available",
            "slam_toolbox_memory_add",
            "slam_toolbox_memory_search",
        ],
    }


__all__ = [
    "is_slam_toolbox_available",
    "slam_toolbox_memory_add",
    "slam_toolbox_memory_search",
    "slam_toolbox_get_info",
]

if _SLAM_TOOLBOX_AVAILABLE:
    _logger.info("SLAM Toolbox adapter configured")
else:
    _logger.debug("SLAM Toolbox adapter not configured")
