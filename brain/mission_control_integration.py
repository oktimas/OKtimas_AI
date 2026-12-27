"""mission-control integration for OKTIMAS.

mission-control (MIT) [19] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/crshdn/mission-control

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MISSION_CONTROL_URL',)
_MISSION_CONTROL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MISSION_CONTROL_ENDPOINT = _val
        break
_MISSION_CONTROL_AVAILABLE = bool(_MISSION_CONTROL_ENDPOINT)
_MISSION_CONTROL_IMPORT_ERROR = None if _MISSION_CONTROL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mission-control adapter"
)


_logger = logging.getLogger("oktimas.mission_control")


def is_mission_control_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MISSION_CONTROL_AVAILABLE


def mission_control_memory_add(text: str, namespace: str = "mission_control") -> str:
    """Store a note in the OKTIMAS memory layer under the mission-control namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mission_control_memory_search(query: str, namespace: str = "mission_control", k: int = 3) -> list:
    """Search OKTIMAS memory for mission-control notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mission_control_get_info() -> dict:
    """Return mission-control integration info for discovery/registry."""
    return {
        "name": "mission-control",
        "repo": "https://github.com/crshdn/mission-control",
        "license": "MIT",
        "kind": "adapter",
        "available": _MISSION_CONTROL_AVAILABLE,
        "load_error": _MISSION_CONTROL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mission_control_available",
            "mission_control_memory_add",
            "mission_control_memory_search",
        ],
    }


__all__ = [
    "is_mission_control_available",
    "mission_control_memory_add",
    "mission_control_memory_search",
    "mission_control_get_info",
]

if _MISSION_CONTROL_AVAILABLE:
    _logger.info("mission-control adapter configured")
else:
    _logger.debug("mission-control adapter not configured")
