"""ArduPilot integration for OKTIMAS.

Autopilot MAVLink control.
https://github.com/ArduPilot/ardupilot

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ARDUPILOT_AVAILABLE = False
_ARDUPILOT_IMPORT_ERROR = None
try:
    import pymavlink  # type: ignore
    _ARDUPILOT_AVAILABLE = True
    _ARDUPILOT_IMPORT_ERROR = None
except Exception as exc:
    _ARDUPILOT_AVAILABLE = False
    _ARDUPILOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ardupilot")
_ENV_REQUIRED = ('ARDUPILOT_DIR',)


def is_ardupilot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ARDUPILOT_AVAILABLE


def ardupilot_memory_add(text: str, namespace: str = "ardupilot") -> str:
    """Store a note in the OKTIMAS memory layer under the ArduPilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ardupilot_memory_search(query: str, namespace: str = "ardupilot", k: int = 3) -> list:
    """Search OKTIMAS memory for ArduPilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ardupilot_get_info() -> dict:
    """Return ArduPilot integration info for discovery/registry."""
    info = {
        "name": "ArduPilot",
        "repo": "https://github.com/ArduPilot/ardupilot",
        "license": "GPL-3.0",
        "package": "pymavlink",
        "available": _ARDUPILOT_AVAILABLE,
        "load_error": _ARDUPILOT_IMPORT_ERROR,
        "capabilities": [
            "is_ardupilot_available",
            "ardupilot_memory_add",
            "ardupilot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ardupilot_available",
    "ardupilot_memory_add",
    "ardupilot_memory_search",
    "ardupilot_get_info",
]

if _ARDUPILOT_AVAILABLE:
    _logger.info("ArduPilot integration loaded")
else:
    _logger.debug("ArduPilot not available - no-op bridge")
