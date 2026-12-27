"""agentic-fleet-hub integration for OKTIMAS.

agentic-fleet-hub (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ursushoribilismusic/agentic-fleet-hub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTIC_FLEET_HUB_URL',)
_AGENTIC_FLEET_HUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTIC_FLEET_HUB_ENDPOINT = _val
        break
_AGENTIC_FLEET_HUB_AVAILABLE = bool(_AGENTIC_FLEET_HUB_ENDPOINT)
_AGENTIC_FLEET_HUB_IMPORT_ERROR = None if _AGENTIC_FLEET_HUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentic-fleet-hub adapter"
)


_logger = logging.getLogger("oktimas.agentic_fleet_hub")


def is_agentic_fleet_hub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTIC_FLEET_HUB_AVAILABLE


def agentic_fleet_hub_memory_add(text: str, namespace: str = "agentic_fleet_hub") -> str:
    """Store a note in the OKTIMAS memory layer under the agentic-fleet-hub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentic_fleet_hub_memory_search(query: str, namespace: str = "agentic_fleet_hub", k: int = 3) -> list:
    """Search OKTIMAS memory for agentic-fleet-hub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentic_fleet_hub_get_info() -> dict:
    """Return agentic-fleet-hub integration info for discovery/registry."""
    return {
        "name": "agentic-fleet-hub",
        "repo": "https://github.com/ursushoribilismusic/agentic-fleet-hub",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTIC_FLEET_HUB_AVAILABLE,
        "load_error": _AGENTIC_FLEET_HUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentic_fleet_hub_available",
            "agentic_fleet_hub_memory_add",
            "agentic_fleet_hub_memory_search",
        ],
    }


__all__ = [
    "is_agentic_fleet_hub_available",
    "agentic_fleet_hub_memory_add",
    "agentic_fleet_hub_memory_search",
    "agentic_fleet_hub_get_info",
]

if _AGENTIC_FLEET_HUB_AVAILABLE:
    _logger.info("agentic-fleet-hub adapter configured")
else:
    _logger.debug("agentic-fleet-hub adapter not configured")
