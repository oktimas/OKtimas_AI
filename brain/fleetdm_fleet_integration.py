"""fleetdm/fleet integration for OKTIMAS.

fleetdm/fleet (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fleetdm/fleet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLEETDM_FLEET_URL',)
_FLEETDM_FLEET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLEETDM_FLEET_ENDPOINT = _val
        break
_FLEETDM_FLEET_AVAILABLE = bool(_FLEETDM_FLEET_ENDPOINT)
_FLEETDM_FLEET_IMPORT_ERROR = None if _FLEETDM_FLEET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fleetdm/fleet adapter"
)


_logger = logging.getLogger("oktimas.fleetdm_fleet")


def is_fleetdm_fleet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLEETDM_FLEET_AVAILABLE


def fleetdm_fleet_memory_add(text: str, namespace: str = "fleetdm_fleet") -> str:
    """Store a note in the OKTIMAS memory layer under the fleetdm/fleet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fleetdm_fleet_memory_search(query: str, namespace: str = "fleetdm_fleet", k: int = 3) -> list:
    """Search OKTIMAS memory for fleetdm/fleet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fleetdm_fleet_get_info() -> dict:
    """Return fleetdm/fleet integration info for discovery/registry."""
    return {
        "name": "fleetdm/fleet",
        "repo": "https://github.com/fleetdm/fleet",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLEETDM_FLEET_AVAILABLE,
        "load_error": _FLEETDM_FLEET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fleetdm_fleet_available",
            "fleetdm_fleet_memory_add",
            "fleetdm_fleet_memory_search",
        ],
    }


__all__ = [
    "is_fleetdm_fleet_available",
    "fleetdm_fleet_memory_add",
    "fleetdm_fleet_memory_search",
    "fleetdm_fleet_get_info",
]

if _FLEETDM_FLEET_AVAILABLE:
    _logger.info("fleetdm/fleet adapter configured")
else:
    _logger.debug("fleetdm/fleet adapter not configured")
