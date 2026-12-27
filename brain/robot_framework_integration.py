"""Robot Framework integration for OKTIMAS.

Robot Framework (Apache License 2.0) [56] — optional Python package bridge with OKTIMAS memory.
https://github.com/robotframework/robotframework

License: Apache License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ROBOT_FRAMEWORK_AVAILABLE = False
_ROBOT_FRAMEWORK_IMPORT_ERROR = None
try:
    import robot  # type: ignore  # pip package: robotframework
    _ROBOT_FRAMEWORK_AVAILABLE = True
    _ROBOT_FRAMEWORK_IMPORT_ERROR = None
except BaseException as exc:
    _ROBOT_FRAMEWORK_AVAILABLE = False
    _ROBOT_FRAMEWORK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.robot_framework")
_ENV_REQUIRED = ('ROBOT_FRAMEWORK_URL',)


def is_robot_framework_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ROBOT_FRAMEWORK_AVAILABLE


def robot_framework_memory_add(text: str, namespace: str = "robot_framework") -> str:
    """Store a note in the OKTIMAS memory layer under the Robot Framework namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def robot_framework_memory_search(query: str, namespace: str = "robot_framework", k: int = 3) -> list:
    """Search OKTIMAS memory for Robot Framework notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def robot_framework_get_info() -> dict:
    """Return Robot Framework integration info for discovery/registry."""
    info = {
        "name": "Robot Framework",
        "repo": "https://github.com/robotframework/robotframework",
        "license": "Apache License 2.0",
        "package": "robotframework",
        "available": _ROBOT_FRAMEWORK_AVAILABLE,
        "load_error": _ROBOT_FRAMEWORK_IMPORT_ERROR,
        "capabilities": [
            "is_robot_framework_available",
            "robot_framework_memory_add",
            "robot_framework_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_robot_framework_available",
    "robot_framework_memory_add",
    "robot_framework_memory_search",
    "robot_framework_get_info",
]

if _ROBOT_FRAMEWORK_AVAILABLE:
    _logger.info("Robot Framework integration loaded")
else:
    _logger.debug("Robot Framework not available - no-op bridge")
