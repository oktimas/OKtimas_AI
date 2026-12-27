"""OpenEnergyDashboard/OpenEnergyDashboard integration for OKTIMAS.

OpenEnergyDashboard/OpenEnergyDashboard (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenEnergyDashboard/OpenEnergyDashboard

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_URL',)
_OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_ENDPOINT = _val
        break
_OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_AVAILABLE = bool(_OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_ENDPOINT)
_OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_IMPORT_ERROR = None if _OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenEnergyDashboard/OpenEnergyDashboard adapter"
)


_logger = logging.getLogger("oktimas.openenergydashboard_openenergydashboard")


def is_openenergydashboard_openenergydashboard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_AVAILABLE


def openenergydashboard_openenergydashboard_memory_add(text: str, namespace: str = "openenergydashboard_openenergydashboard") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenEnergyDashboard/OpenEnergyDashboard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openenergydashboard_openenergydashboard_memory_search(query: str, namespace: str = "openenergydashboard_openenergydashboard", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenEnergyDashboard/OpenEnergyDashboard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openenergydashboard_openenergydashboard_get_info() -> dict:
    """Return OpenEnergyDashboard/OpenEnergyDashboard integration info for discovery/registry."""
    return {
        "name": "OpenEnergyDashboard/OpenEnergyDashboard",
        "repo": "https://github.com/OpenEnergyDashboard/OpenEnergyDashboard",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_AVAILABLE,
        "load_error": _OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openenergydashboard_openenergydashboard_available",
            "openenergydashboard_openenergydashboard_memory_add",
            "openenergydashboard_openenergydashboard_memory_search",
        ],
    }


__all__ = [
    "is_openenergydashboard_openenergydashboard_available",
    "openenergydashboard_openenergydashboard_memory_add",
    "openenergydashboard_openenergydashboard_memory_search",
    "openenergydashboard_openenergydashboard_get_info",
]

if _OPENENERGYDASHBOARD_OPENENERGYDASHBOARD_AVAILABLE:
    _logger.info("OpenEnergyDashboard/OpenEnergyDashboard adapter configured")
else:
    _logger.debug("OpenEnergyDashboard/OpenEnergyDashboard adapter not configured")
