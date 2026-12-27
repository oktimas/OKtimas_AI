"""carla integration for OKTIMAS.

carla (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/carla-simulator/carla

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CARLA_SIMULATOR_CARLA_URL',)
_CARLA_SIMULATOR_CARLA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CARLA_SIMULATOR_CARLA_ENDPOINT = _val
        break
_CARLA_SIMULATOR_CARLA_AVAILABLE = bool(_CARLA_SIMULATOR_CARLA_ENDPOINT)
_CARLA_SIMULATOR_CARLA_IMPORT_ERROR = None if _CARLA_SIMULATOR_CARLA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the carla adapter"
)


_logger = logging.getLogger("oktimas.carla_simulator_carla")


def is_carla_simulator_carla_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CARLA_SIMULATOR_CARLA_AVAILABLE


def carla_simulator_carla_memory_add(text: str, namespace: str = "carla_simulator_carla") -> str:
    """Store a note in the OKTIMAS memory layer under the carla namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def carla_simulator_carla_memory_search(query: str, namespace: str = "carla_simulator_carla", k: int = 3) -> list:
    """Search OKTIMAS memory for carla notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def carla_simulator_carla_get_info() -> dict:
    """Return carla integration info for discovery/registry."""
    return {
        "name": "carla",
        "repo": "https://github.com/carla-simulator/carla",
        "license": "MIT",
        "kind": "adapter",
        "available": _CARLA_SIMULATOR_CARLA_AVAILABLE,
        "load_error": _CARLA_SIMULATOR_CARLA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_carla_simulator_carla_available",
            "carla_simulator_carla_memory_add",
            "carla_simulator_carla_memory_search",
        ],
    }


__all__ = [
    "is_carla_simulator_carla_available",
    "carla_simulator_carla_memory_add",
    "carla_simulator_carla_memory_search",
    "carla_simulator_carla_get_info",
]

if _CARLA_SIMULATOR_CARLA_AVAILABLE:
    _logger.info("carla adapter configured")
else:
    _logger.debug("carla adapter not configured")
