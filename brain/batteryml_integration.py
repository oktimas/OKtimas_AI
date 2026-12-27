"""BatteryML integration for OKTIMAS.

BatteryML (unverified) [828] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/BatteryML

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BATTERYML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BATTERYML_ENDPOINT = _val
        break
_BATTERYML_AVAILABLE = bool(_BATTERYML_ENDPOINT)
_BATTERYML_IMPORT_ERROR = None if _BATTERYML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BatteryML adapter"
)


_logger = logging.getLogger("oktimas.batteryml")


def is_batteryml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BATTERYML_AVAILABLE


def batteryml_memory_add(text: str, namespace: str = "batteryml") -> str:
    """Store a note in the OKTIMAS memory layer under the BatteryML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def batteryml_memory_search(query: str, namespace: str = "batteryml", k: int = 3) -> list:
    """Search OKTIMAS memory for BatteryML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def batteryml_get_info() -> dict:
    """Return BatteryML integration info for discovery/registry."""
    return {
        "name": "BatteryML",
        "repo": "https://github.com/microsoft/BatteryML",
        "license": "unverified",
        "kind": "adapter",
        "available": _BATTERYML_AVAILABLE,
        "load_error": _BATTERYML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_batteryml_available",
            "batteryml_memory_add",
            "batteryml_memory_search",
        ],
    }


__all__ = [
    "is_batteryml_available",
    "batteryml_memory_add",
    "batteryml_memory_search",
    "batteryml_get_info",
]

if _BATTERYML_AVAILABLE:
    _logger.info("BatteryML adapter configured")
else:
    _logger.debug("BatteryML adapter not configured")
