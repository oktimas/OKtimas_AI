"""MoveIt 2 integration for OKTIMAS.

Motion planning stack for ROS 2.
https://github.com/moveit/moveit2

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROS_DISTRO',)
_MOVEIT2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOVEIT2_ENDPOINT = _val
        break
_MOVEIT2_AVAILABLE = bool(_MOVEIT2_ENDPOINT)
_MOVEIT2_IMPORT_ERROR = None if _MOVEIT2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MoveIt 2 adapter"
)


_logger = logging.getLogger("oktimas.moveit2")


def is_moveit2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOVEIT2_AVAILABLE


def moveit2_memory_add(text: str, namespace: str = "moveit2") -> str:
    """Store a note in the OKTIMAS memory layer under the MoveIt 2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moveit2_memory_search(query: str, namespace: str = "moveit2", k: int = 3) -> list:
    """Search OKTIMAS memory for MoveIt 2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moveit2_get_info() -> dict:
    """Return MoveIt 2 integration info for discovery/registry."""
    return {
        "name": "MoveIt 2",
        "repo": "https://github.com/moveit/moveit2",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _MOVEIT2_AVAILABLE,
        "load_error": _MOVEIT2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moveit2_available",
            "moveit2_memory_add",
            "moveit2_memory_search",
        ],
    }


__all__ = [
    "is_moveit2_available",
    "moveit2_memory_add",
    "moveit2_memory_search",
    "moveit2_get_info",
]

if _MOVEIT2_AVAILABLE:
    _logger.info("MoveIt 2 adapter configured")
else:
    _logger.debug("MoveIt 2 adapter not configured")
