"""UniversalRobots/Universal_Robots_ROS_Driver integration for OKTIMAS.

UniversalRobots/Universal_Robots_ROS_Driver (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/universalrobots/universal_robots_ros_driver

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_URL',)
_UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_ENDPOINT = _val
        break
_UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_AVAILABLE = bool(_UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_ENDPOINT)
_UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_IMPORT_ERROR = None if _UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UniversalRobots/Universal_Robots_ROS_Driver adapter"
)


_logger = logging.getLogger("oktimas.universalrobots_universal_robots_ros_driver")


def is_universalrobots_universal_robots_ros_driver_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_AVAILABLE


def universalrobots_universal_robots_ros_driver_memory_add(text: str, namespace: str = "universalrobots_universal_robots_ros_driver") -> str:
    """Store a note in the OKTIMAS memory layer under the UniversalRobots/Universal_Robots_ROS_Driver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def universalrobots_universal_robots_ros_driver_memory_search(query: str, namespace: str = "universalrobots_universal_robots_ros_driver", k: int = 3) -> list:
    """Search OKTIMAS memory for UniversalRobots/Universal_Robots_ROS_Driver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def universalrobots_universal_robots_ros_driver_get_info() -> dict:
    """Return UniversalRobots/Universal_Robots_ROS_Driver integration info for discovery/registry."""
    return {
        "name": "UniversalRobots/Universal_Robots_ROS_Driver",
        "repo": "https://github.com/universalrobots/universal_robots_ros_driver",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_AVAILABLE,
        "load_error": _UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_universalrobots_universal_robots_ros_driver_available",
            "universalrobots_universal_robots_ros_driver_memory_add",
            "universalrobots_universal_robots_ros_driver_memory_search",
        ],
    }


__all__ = [
    "is_universalrobots_universal_robots_ros_driver_available",
    "universalrobots_universal_robots_ros_driver_memory_add",
    "universalrobots_universal_robots_ros_driver_memory_search",
    "universalrobots_universal_robots_ros_driver_get_info",
]

if _UNIVERSALROBOTS_UNIVERSAL_ROBOTS_ROS_DRIVER_AVAILABLE:
    _logger.info("UniversalRobots/Universal_Robots_ROS_Driver adapter configured")
else:
    _logger.debug("UniversalRobots/Universal_Robots_ROS_Driver adapter not configured")
