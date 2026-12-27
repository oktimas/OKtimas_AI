"""ESPHome integration for OKTIMAS.

ESPHome (unverified) [800] — optional Python package bridge with OKTIMAS memory.
https://github.com/esphome/esphome

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ESPHOME_AVAILABLE = False
_ESPHOME_IMPORT_ERROR = None
try:
    import esphome  # type: ignore
    _ESPHOME_AVAILABLE = True
    _ESPHOME_IMPORT_ERROR = None
except BaseException as exc:
    _ESPHOME_AVAILABLE = False
    _ESPHOME_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.esphome")
_ENV_REQUIRED = ()


def is_esphome_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ESPHOME_AVAILABLE


def esphome_memory_add(text: str, namespace: str = "esphome") -> str:
    """Store a note in the OKTIMAS memory layer under the ESPHome namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def esphome_memory_search(query: str, namespace: str = "esphome", k: int = 3) -> list:
    """Search OKTIMAS memory for ESPHome notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def esphome_get_info() -> dict:
    """Return ESPHome integration info for discovery/registry."""
    info = {
        "name": "ESPHome",
        "repo": "https://github.com/esphome/esphome",
        "license": "unverified",
        "package": "esphome",
        "available": _ESPHOME_AVAILABLE,
        "load_error": _ESPHOME_IMPORT_ERROR,
        "capabilities": [
            "is_esphome_available",
            "esphome_memory_add",
            "esphome_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_esphome_available",
    "esphome_memory_add",
    "esphome_memory_search",
    "esphome_get_info",
]

if _ESPHOME_AVAILABLE:
    _logger.info("ESPHome integration loaded")
else:
    _logger.debug("ESPHome not available - no-op bridge")
