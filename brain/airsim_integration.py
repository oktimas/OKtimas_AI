"""AirSim integration for OKTIMAS.

AirSim (MIT) [307] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/AirSim

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AIRSIM_AVAILABLE = False
_AIRSIM_IMPORT_ERROR = None
try:
    import airsim  # type: ignore
    _AIRSIM_AVAILABLE = True
    _AIRSIM_IMPORT_ERROR = None
except Exception as exc:
    _AIRSIM_AVAILABLE = False
    _AIRSIM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.airsim")
_ENV_REQUIRED = ()


def is_airsim_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AIRSIM_AVAILABLE


def airsim_memory_add(text: str, namespace: str = "airsim") -> str:
    """Store a note in the OKTIMAS memory layer under the AirSim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def airsim_memory_search(query: str, namespace: str = "airsim", k: int = 3) -> list:
    """Search OKTIMAS memory for AirSim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def airsim_get_info() -> dict:
    """Return AirSim integration info for discovery/registry."""
    info = {
        "name": "AirSim",
        "repo": "https://github.com/microsoft/AirSim",
        "license": "MIT",
        "package": "airsim",
        "available": _AIRSIM_AVAILABLE,
        "load_error": _AIRSIM_IMPORT_ERROR,
        "capabilities": [
            "is_airsim_available",
            "airsim_memory_add",
            "airsim_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_airsim_available",
    "airsim_memory_add",
    "airsim_memory_search",
    "airsim_get_info",
]

if _AIRSIM_AVAILABLE:
    _logger.info("AirSim integration loaded")
else:
    _logger.debug("AirSim not available - no-op bridge")
