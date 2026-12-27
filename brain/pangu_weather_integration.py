"""Pangu-Weather integration for OKTIMAS.

Pangu-Weather (unverified) [840] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/198808xc/Pangu-Weather

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PANGU_WEATHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PANGU_WEATHER_ENDPOINT = _val
        break
_PANGU_WEATHER_AVAILABLE = bool(_PANGU_WEATHER_ENDPOINT)
_PANGU_WEATHER_IMPORT_ERROR = None if _PANGU_WEATHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Pangu-Weather adapter"
)


_logger = logging.getLogger("oktimas.pangu_weather")


def is_pangu_weather_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PANGU_WEATHER_AVAILABLE


def pangu_weather_memory_add(text: str, namespace: str = "pangu_weather") -> str:
    """Store a note in the OKTIMAS memory layer under the Pangu-Weather namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pangu_weather_memory_search(query: str, namespace: str = "pangu_weather", k: int = 3) -> list:
    """Search OKTIMAS memory for Pangu-Weather notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pangu_weather_get_info() -> dict:
    """Return Pangu-Weather integration info for discovery/registry."""
    return {
        "name": "Pangu-Weather",
        "repo": "https://github.com/198808xc/Pangu-Weather",
        "license": "unverified",
        "kind": "adapter",
        "available": _PANGU_WEATHER_AVAILABLE,
        "load_error": _PANGU_WEATHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pangu_weather_available",
            "pangu_weather_memory_add",
            "pangu_weather_memory_search",
        ],
    }


__all__ = [
    "is_pangu_weather_available",
    "pangu_weather_memory_add",
    "pangu_weather_memory_search",
    "pangu_weather_get_info",
]

if _PANGU_WEATHER_AVAILABLE:
    _logger.info("Pangu-Weather adapter configured")
else:
    _logger.debug("Pangu-Weather adapter not configured")
