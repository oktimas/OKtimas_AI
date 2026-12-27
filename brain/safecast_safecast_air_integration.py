"""Safecast/safecast-air integration for OKTIMAS.

Safecast/safecast-air (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Safecast/safecast-air

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAFECAST_SAFECAST_AIR_URL',)
_SAFECAST_SAFECAST_AIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAFECAST_SAFECAST_AIR_ENDPOINT = _val
        break
_SAFECAST_SAFECAST_AIR_AVAILABLE = bool(_SAFECAST_SAFECAST_AIR_ENDPOINT)
_SAFECAST_SAFECAST_AIR_IMPORT_ERROR = None if _SAFECAST_SAFECAST_AIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Safecast/safecast-air adapter"
)


_logger = logging.getLogger("oktimas.safecast_safecast_air")


def is_safecast_safecast_air_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAFECAST_SAFECAST_AIR_AVAILABLE


def safecast_safecast_air_memory_add(text: str, namespace: str = "safecast_safecast_air") -> str:
    """Store a note in the OKTIMAS memory layer under the Safecast/safecast-air namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def safecast_safecast_air_memory_search(query: str, namespace: str = "safecast_safecast_air", k: int = 3) -> list:
    """Search OKTIMAS memory for Safecast/safecast-air notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def safecast_safecast_air_get_info() -> dict:
    """Return Safecast/safecast-air integration info for discovery/registry."""
    return {
        "name": "Safecast/safecast-air",
        "repo": "https://github.com/Safecast/safecast-air",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAFECAST_SAFECAST_AIR_AVAILABLE,
        "load_error": _SAFECAST_SAFECAST_AIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_safecast_safecast_air_available",
            "safecast_safecast_air_memory_add",
            "safecast_safecast_air_memory_search",
        ],
    }


__all__ = [
    "is_safecast_safecast_air_available",
    "safecast_safecast_air_memory_add",
    "safecast_safecast_air_memory_search",
    "safecast_safecast_air_get_info",
]

if _SAFECAST_SAFECAST_AIR_AVAILABLE:
    _logger.info("Safecast/safecast-air adapter configured")
else:
    _logger.debug("Safecast/safecast-air adapter not configured")
