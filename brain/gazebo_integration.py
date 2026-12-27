"""Gazebo integration for OKTIMAS.

Robot simulation CLI.
https://github.com/gazebosim/gz-sim

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GZ_SIM_BIN',)
_GAZEBO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GAZEBO_ENDPOINT = _val
        break
_GAZEBO_AVAILABLE = bool(_GAZEBO_ENDPOINT)
_GAZEBO_IMPORT_ERROR = None if _GAZEBO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Gazebo adapter"
)


_logger = logging.getLogger("oktimas.gazebo")


def is_gazebo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GAZEBO_AVAILABLE


def gazebo_memory_add(text: str, namespace: str = "gazebo") -> str:
    """Store a note in the OKTIMAS memory layer under the Gazebo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gazebo_memory_search(query: str, namespace: str = "gazebo", k: int = 3) -> list:
    """Search OKTIMAS memory for Gazebo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gazebo_get_info() -> dict:
    """Return Gazebo integration info for discovery/registry."""
    return {
        "name": "Gazebo",
        "repo": "https://github.com/gazebosim/gz-sim",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GAZEBO_AVAILABLE,
        "load_error": _GAZEBO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gazebo_available",
            "gazebo_memory_add",
            "gazebo_memory_search",
        ],
    }


__all__ = [
    "is_gazebo_available",
    "gazebo_memory_add",
    "gazebo_memory_search",
    "gazebo_get_info",
]

if _GAZEBO_AVAILABLE:
    _logger.info("Gazebo adapter configured")
else:
    _logger.debug("Gazebo adapter not configured")
