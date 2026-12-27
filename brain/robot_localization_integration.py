"""robot_localization integration for OKTIMAS.

robot_localization (unverified) [170] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cra-ros-pkg/robot_localization

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBOT_LOCALIZATION_URL',)
_ROBOT_LOCALIZATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBOT_LOCALIZATION_ENDPOINT = _val
        break
_ROBOT_LOCALIZATION_AVAILABLE = bool(_ROBOT_LOCALIZATION_ENDPOINT)
_ROBOT_LOCALIZATION_IMPORT_ERROR = None if _ROBOT_LOCALIZATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the robot_localization adapter"
)


_logger = logging.getLogger("oktimas.robot_localization")


def is_robot_localization_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBOT_LOCALIZATION_AVAILABLE


def robot_localization_memory_add(text: str, namespace: str = "robot_localization") -> str:
    """Store a note in the OKTIMAS memory layer under the robot_localization namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def robot_localization_memory_search(query: str, namespace: str = "robot_localization", k: int = 3) -> list:
    """Search OKTIMAS memory for robot_localization notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def robot_localization_get_info() -> dict:
    """Return robot_localization integration info for discovery/registry."""
    return {
        "name": "robot_localization",
        "repo": "https://github.com/cra-ros-pkg/robot_localization",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBOT_LOCALIZATION_AVAILABLE,
        "load_error": _ROBOT_LOCALIZATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_robot_localization_available",
            "robot_localization_memory_add",
            "robot_localization_memory_search",
        ],
    }


__all__ = [
    "is_robot_localization_available",
    "robot_localization_memory_add",
    "robot_localization_memory_search",
    "robot_localization_get_info",
]

if _ROBOT_LOCALIZATION_AVAILABLE:
    _logger.info("robot_localization adapter configured")
else:
    _logger.debug("robot_localization adapter not configured")
