"""Ride-The-Lightning/RTL integration for OKTIMAS.

Ride-The-Lightning/RTL (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ride-the-lightning/rtl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RIDE_THE_LIGHTNING_RTL_URL',)
_RIDE_THE_LIGHTNING_RTL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RIDE_THE_LIGHTNING_RTL_ENDPOINT = _val
        break
_RIDE_THE_LIGHTNING_RTL_AVAILABLE = bool(_RIDE_THE_LIGHTNING_RTL_ENDPOINT)
_RIDE_THE_LIGHTNING_RTL_IMPORT_ERROR = None if _RIDE_THE_LIGHTNING_RTL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ride-The-Lightning/RTL adapter"
)


_logger = logging.getLogger("oktimas.ride_the_lightning_rtl")


def is_ride_the_lightning_rtl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RIDE_THE_LIGHTNING_RTL_AVAILABLE


def ride_the_lightning_rtl_memory_add(text: str, namespace: str = "ride_the_lightning_rtl") -> str:
    """Store a note in the OKTIMAS memory layer under the Ride-The-Lightning/RTL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ride_the_lightning_rtl_memory_search(query: str, namespace: str = "ride_the_lightning_rtl", k: int = 3) -> list:
    """Search OKTIMAS memory for Ride-The-Lightning/RTL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ride_the_lightning_rtl_get_info() -> dict:
    """Return Ride-The-Lightning/RTL integration info for discovery/registry."""
    return {
        "name": "Ride-The-Lightning/RTL",
        "repo": "https://github.com/ride-the-lightning/rtl",
        "license": "unverified",
        "kind": "adapter",
        "available": _RIDE_THE_LIGHTNING_RTL_AVAILABLE,
        "load_error": _RIDE_THE_LIGHTNING_RTL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ride_the_lightning_rtl_available",
            "ride_the_lightning_rtl_memory_add",
            "ride_the_lightning_rtl_memory_search",
        ],
    }


__all__ = [
    "is_ride_the_lightning_rtl_available",
    "ride_the_lightning_rtl_memory_add",
    "ride_the_lightning_rtl_memory_search",
    "ride_the_lightning_rtl_get_info",
]

if _RIDE_THE_LIGHTNING_RTL_AVAILABLE:
    _logger.info("Ride-The-Lightning/RTL adapter configured")
else:
    _logger.debug("Ride-The-Lightning/RTL adapter not configured")
