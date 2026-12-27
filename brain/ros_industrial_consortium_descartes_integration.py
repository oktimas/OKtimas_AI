"""ros-industrial-consortium/descartes integration for OKTIMAS.

ros-industrial-consortium/descartes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ros-industrial-consortium/descartes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_URL',)
_ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_ENDPOINT = _val
        break
_ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_AVAILABLE = bool(_ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_ENDPOINT)
_ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_IMPORT_ERROR = None if _ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ros-industrial-consortium/descartes adapter"
)


_logger = logging.getLogger("oktimas.ros_industrial_consortium_descartes")


def is_ros_industrial_consortium_descartes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_AVAILABLE


def ros_industrial_consortium_descartes_memory_add(text: str, namespace: str = "ros_industrial_consortium_descartes") -> str:
    """Store a note in the OKTIMAS memory layer under the ros-industrial-consortium/descartes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ros_industrial_consortium_descartes_memory_search(query: str, namespace: str = "ros_industrial_consortium_descartes", k: int = 3) -> list:
    """Search OKTIMAS memory for ros-industrial-consortium/descartes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ros_industrial_consortium_descartes_get_info() -> dict:
    """Return ros-industrial-consortium/descartes integration info for discovery/registry."""
    return {
        "name": "ros-industrial-consortium/descartes",
        "repo": "https://github.com/ros-industrial-consortium/descartes",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_AVAILABLE,
        "load_error": _ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ros_industrial_consortium_descartes_available",
            "ros_industrial_consortium_descartes_memory_add",
            "ros_industrial_consortium_descartes_memory_search",
        ],
    }


__all__ = [
    "is_ros_industrial_consortium_descartes_available",
    "ros_industrial_consortium_descartes_memory_add",
    "ros_industrial_consortium_descartes_memory_search",
    "ros_industrial_consortium_descartes_get_info",
]

if _ROS_INDUSTRIAL_CONSORTIUM_DESCARTES_AVAILABLE:
    _logger.info("ros-industrial-consortium/descartes adapter configured")
else:
    _logger.debug("ros-industrial-consortium/descartes adapter not configured")
