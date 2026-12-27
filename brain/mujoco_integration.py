"""MuJoCo integration for OKTIMAS.

Physics simulation engine.
https://github.com/google-deepmind/mujoco

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MUJOCO_AVAILABLE = False
_MUJOCO_IMPORT_ERROR = None
try:
    import mujoco  # type: ignore
    _MUJOCO_AVAILABLE = True
    _MUJOCO_IMPORT_ERROR = None
except Exception as exc:
    _MUJOCO_AVAILABLE = False
    _MUJOCO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mujoco")
_ENV_REQUIRED = ()


def is_mujoco_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MUJOCO_AVAILABLE


def mujoco_memory_add(text: str, namespace: str = "mujoco") -> str:
    """Store a note in the OKTIMAS memory layer under the MuJoCo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mujoco_memory_search(query: str, namespace: str = "mujoco", k: int = 3) -> list:
    """Search OKTIMAS memory for MuJoCo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mujoco_get_info() -> dict:
    """Return MuJoCo integration info for discovery/registry."""
    info = {
        "name": "MuJoCo",
        "repo": "https://github.com/google-deepmind/mujoco",
        "license": "Apache-2.0",
        "package": "mujoco",
        "available": _MUJOCO_AVAILABLE,
        "load_error": _MUJOCO_IMPORT_ERROR,
        "capabilities": [
            "is_mujoco_available",
            "mujoco_memory_add",
            "mujoco_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mujoco_available",
    "mujoco_memory_add",
    "mujoco_memory_search",
    "mujoco_get_info",
]

if _MUJOCO_AVAILABLE:
    _logger.info("MuJoCo integration loaded")
else:
    _logger.debug("MuJoCo not available - no-op bridge")
