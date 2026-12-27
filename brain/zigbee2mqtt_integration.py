"""Zigbee2MQTT integration for OKTIMAS.

Zigbee2MQTT (unverified) [799] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Koenkk/zigbee2mqtt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZIGBEE2MQTT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZIGBEE2MQTT_ENDPOINT = _val
        break
_ZIGBEE2MQTT_AVAILABLE = bool(_ZIGBEE2MQTT_ENDPOINT)
_ZIGBEE2MQTT_IMPORT_ERROR = None if _ZIGBEE2MQTT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zigbee2MQTT adapter"
)


_logger = logging.getLogger("oktimas.zigbee2mqtt")


def is_zigbee2mqtt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZIGBEE2MQTT_AVAILABLE


def zigbee2mqtt_memory_add(text: str, namespace: str = "zigbee2mqtt") -> str:
    """Store a note in the OKTIMAS memory layer under the Zigbee2MQTT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zigbee2mqtt_memory_search(query: str, namespace: str = "zigbee2mqtt", k: int = 3) -> list:
    """Search OKTIMAS memory for Zigbee2MQTT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zigbee2mqtt_get_info() -> dict:
    """Return Zigbee2MQTT integration info for discovery/registry."""
    return {
        "name": "Zigbee2MQTT",
        "repo": "https://github.com/Koenkk/zigbee2mqtt",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZIGBEE2MQTT_AVAILABLE,
        "load_error": _ZIGBEE2MQTT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zigbee2mqtt_available",
            "zigbee2mqtt_memory_add",
            "zigbee2mqtt_memory_search",
        ],
    }


__all__ = [
    "is_zigbee2mqtt_available",
    "zigbee2mqtt_memory_add",
    "zigbee2mqtt_memory_search",
    "zigbee2mqtt_get_info",
]

if _ZIGBEE2MQTT_AVAILABLE:
    _logger.info("Zigbee2MQTT adapter configured")
else:
    _logger.debug("Zigbee2MQTT adapter not configured")
