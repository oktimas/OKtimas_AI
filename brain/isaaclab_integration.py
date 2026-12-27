"""Isaac Lab integration for OKTIMAS.

GPU robot learning on Isaac Sim.
https://github.com/isaac-sim/IsaacLab

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ISAACLAB_DIR',)
_ISAACLAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ISAACLAB_ENDPOINT = _val
        break
_ISAACLAB_AVAILABLE = bool(_ISAACLAB_ENDPOINT)
_ISAACLAB_IMPORT_ERROR = None if _ISAACLAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Isaac Lab adapter"
)


_logger = logging.getLogger("oktimas.isaaclab")


def is_isaaclab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ISAACLAB_AVAILABLE


def isaaclab_memory_add(text: str, namespace: str = "isaaclab") -> str:
    """Store a note in the OKTIMAS memory layer under the Isaac Lab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def isaaclab_memory_search(query: str, namespace: str = "isaaclab", k: int = 3) -> list:
    """Search OKTIMAS memory for Isaac Lab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def isaaclab_get_info() -> dict:
    """Return Isaac Lab integration info for discovery/registry."""
    return {
        "name": "Isaac Lab",
        "repo": "https://github.com/isaac-sim/IsaacLab",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _ISAACLAB_AVAILABLE,
        "load_error": _ISAACLAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_isaaclab_available",
            "isaaclab_memory_add",
            "isaaclab_memory_search",
        ],
    }


__all__ = [
    "is_isaaclab_available",
    "isaaclab_memory_add",
    "isaaclab_memory_search",
    "isaaclab_get_info",
]

if _ISAACLAB_AVAILABLE:
    _logger.info("Isaac Lab adapter configured")
else:
    _logger.debug("Isaac Lab adapter not configured")
