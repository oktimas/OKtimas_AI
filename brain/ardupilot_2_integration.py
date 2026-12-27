"""ArduPilot/ardupilot integration for OKTIMAS.

ArduPilot/ardupilot (unverified) [1275] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ArduPilot/ardupilot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ARDUPILOT_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARDUPILOT_2_ENDPOINT = _val
        break
_ARDUPILOT_2_AVAILABLE = bool(_ARDUPILOT_2_ENDPOINT)
_ARDUPILOT_2_IMPORT_ERROR = None if _ARDUPILOT_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ArduPilot/ardupilot adapter"
)


_logger = logging.getLogger("oktimas.ardupilot_2")


def is_ardupilot_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARDUPILOT_2_AVAILABLE


def ardupilot_2_memory_add(text: str, namespace: str = "ardupilot_2") -> str:
    """Store a note in the OKTIMAS memory layer under the ArduPilot/ardupilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ardupilot_2_memory_search(query: str, namespace: str = "ardupilot_2", k: int = 3) -> list:
    """Search OKTIMAS memory for ArduPilot/ardupilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ardupilot_2_get_info() -> dict:
    """Return ArduPilot/ardupilot integration info for discovery/registry."""
    return {
        "name": "ArduPilot/ardupilot",
        "repo": "https://github.com/ArduPilot/ardupilot",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARDUPILOT_2_AVAILABLE,
        "load_error": _ARDUPILOT_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ardupilot_2_available",
            "ardupilot_2_memory_add",
            "ardupilot_2_memory_search",
        ],
    }


__all__ = [
    "is_ardupilot_2_available",
    "ardupilot_2_memory_add",
    "ardupilot_2_memory_search",
    "ardupilot_2_get_info",
]

if _ARDUPILOT_2_AVAILABLE:
    _logger.info("ArduPilot/ardupilot adapter configured")
else:
    _logger.debug("ArduPilot/ardupilot adapter not configured")
