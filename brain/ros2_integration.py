"""ROS 2 integration for OKTIMAS.

ROS 2 middleware (rclpy when sourced).
https://github.com/ros2/ros2

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROS_DISTRO',)
_ROS2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROS2_ENDPOINT = _val
        break
_ROS2_AVAILABLE = bool(_ROS2_ENDPOINT)
_ROS2_IMPORT_ERROR = None if _ROS2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ROS 2 adapter"
)


_logger = logging.getLogger("oktimas.ros2")


def is_ros2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROS2_AVAILABLE


def ros2_memory_add(text: str, namespace: str = "ros2") -> str:
    """Store a note in the OKTIMAS memory layer under the ROS 2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ros2_memory_search(query: str, namespace: str = "ros2", k: int = 3) -> list:
    """Search OKTIMAS memory for ROS 2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ros2_get_info() -> dict:
    """Return ROS 2 integration info for discovery/registry."""
    return {
        "name": "ROS 2",
        "repo": "https://github.com/ros2/ros2",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ROS2_AVAILABLE,
        "load_error": _ROS2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ros2_available",
            "ros2_memory_add",
            "ros2_memory_search",
        ],
    }


__all__ = [
    "is_ros2_available",
    "ros2_memory_add",
    "ros2_memory_search",
    "ros2_get_info",
]

if _ROS2_AVAILABLE:
    _logger.info("ROS 2 adapter configured")
else:
    _logger.debug("ROS 2 adapter not configured")
