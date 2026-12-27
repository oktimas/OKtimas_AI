"""Eclipse Mosquitto integration for OKTIMAS.

Eclipse Mosquitto (unverified) [795] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eclipse-mosquitto/mosquitto

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MOSQUITTO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOSQUITTO_ENDPOINT = _val
        break
_MOSQUITTO_AVAILABLE = bool(_MOSQUITTO_ENDPOINT)
_MOSQUITTO_IMPORT_ERROR = None if _MOSQUITTO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Eclipse Mosquitto adapter"
)


_logger = logging.getLogger("oktimas.mosquitto")


def is_mosquitto_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOSQUITTO_AVAILABLE


def mosquitto_memory_add(text: str, namespace: str = "mosquitto") -> str:
    """Store a note in the OKTIMAS memory layer under the Eclipse Mosquitto namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mosquitto_memory_search(query: str, namespace: str = "mosquitto", k: int = 3) -> list:
    """Search OKTIMAS memory for Eclipse Mosquitto notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mosquitto_get_info() -> dict:
    """Return Eclipse Mosquitto integration info for discovery/registry."""
    return {
        "name": "Eclipse Mosquitto",
        "repo": "https://github.com/eclipse-mosquitto/mosquitto",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOSQUITTO_AVAILABLE,
        "load_error": _MOSQUITTO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mosquitto_available",
            "mosquitto_memory_add",
            "mosquitto_memory_search",
        ],
    }


__all__ = [
    "is_mosquitto_available",
    "mosquitto_memory_add",
    "mosquitto_memory_search",
    "mosquitto_get_info",
]

if _MOSQUITTO_AVAILABLE:
    _logger.info("Eclipse Mosquitto adapter configured")
else:
    _logger.debug("Eclipse Mosquitto adapter not configured")
