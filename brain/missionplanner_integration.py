"""ArduPilot/MissionPlanner integration for OKTIMAS.

ArduPilot/MissionPlanner (unverified) [1276] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ArduPilot/MissionPlanner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MISSIONPLANNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MISSIONPLANNER_ENDPOINT = _val
        break
_MISSIONPLANNER_AVAILABLE = bool(_MISSIONPLANNER_ENDPOINT)
_MISSIONPLANNER_IMPORT_ERROR = None if _MISSIONPLANNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ArduPilot/MissionPlanner adapter"
)


_logger = logging.getLogger("oktimas.missionplanner")


def is_missionplanner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MISSIONPLANNER_AVAILABLE


def missionplanner_memory_add(text: str, namespace: str = "missionplanner") -> str:
    """Store a note in the OKTIMAS memory layer under the ArduPilot/MissionPlanner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def missionplanner_memory_search(query: str, namespace: str = "missionplanner", k: int = 3) -> list:
    """Search OKTIMAS memory for ArduPilot/MissionPlanner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def missionplanner_get_info() -> dict:
    """Return ArduPilot/MissionPlanner integration info for discovery/registry."""
    return {
        "name": "ArduPilot/MissionPlanner",
        "repo": "https://github.com/ArduPilot/MissionPlanner",
        "license": "unverified",
        "kind": "adapter",
        "available": _MISSIONPLANNER_AVAILABLE,
        "load_error": _MISSIONPLANNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_missionplanner_available",
            "missionplanner_memory_add",
            "missionplanner_memory_search",
        ],
    }


__all__ = [
    "is_missionplanner_available",
    "missionplanner_memory_add",
    "missionplanner_memory_search",
    "missionplanner_get_info",
]

if _MISSIONPLANNER_AVAILABLE:
    _logger.info("ArduPilot/MissionPlanner adapter configured")
else:
    _logger.debug("ArduPilot/MissionPlanner adapter not configured")
