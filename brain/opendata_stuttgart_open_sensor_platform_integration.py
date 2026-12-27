"""opendata-stuttgart/open-sensor-platform integration for OKTIMAS.

opendata-stuttgart/open-sensor-platform (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opendata-stuttgart/open-sensor-platform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_URL',)
_OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_ENDPOINT = _val
        break
_OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_AVAILABLE = bool(_OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_ENDPOINT)
_OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_IMPORT_ERROR = None if _OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opendata-stuttgart/open-sensor-platform adapter"
)


_logger = logging.getLogger("oktimas.opendata_stuttgart_open_sensor_platform")


def is_opendata_stuttgart_open_sensor_platform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_AVAILABLE


def opendata_stuttgart_open_sensor_platform_memory_add(text: str, namespace: str = "opendata_stuttgart_open_sensor_platform") -> str:
    """Store a note in the OKTIMAS memory layer under the opendata-stuttgart/open-sensor-platform namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opendata_stuttgart_open_sensor_platform_memory_search(query: str, namespace: str = "opendata_stuttgart_open_sensor_platform", k: int = 3) -> list:
    """Search OKTIMAS memory for opendata-stuttgart/open-sensor-platform notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opendata_stuttgart_open_sensor_platform_get_info() -> dict:
    """Return opendata-stuttgart/open-sensor-platform integration info for discovery/registry."""
    return {
        "name": "opendata-stuttgart/open-sensor-platform",
        "repo": "https://github.com/opendata-stuttgart/open-sensor-platform",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_AVAILABLE,
        "load_error": _OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opendata_stuttgart_open_sensor_platform_available",
            "opendata_stuttgart_open_sensor_platform_memory_add",
            "opendata_stuttgart_open_sensor_platform_memory_search",
        ],
    }


__all__ = [
    "is_opendata_stuttgart_open_sensor_platform_available",
    "opendata_stuttgart_open_sensor_platform_memory_add",
    "opendata_stuttgart_open_sensor_platform_memory_search",
    "opendata_stuttgart_open_sensor_platform_get_info",
]

if _OPENDATA_STUTTGART_OPEN_SENSOR_PLATFORM_AVAILABLE:
    _logger.info("opendata-stuttgart/open-sensor-platform adapter configured")
else:
    _logger.debug("opendata-stuttgart/open-sensor-platform adapter not configured")
