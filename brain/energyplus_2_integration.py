"""NREL/EnergyPlus integration for OKTIMAS.

NREL/EnergyPlus (unverified) [1294] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NatLabRockies/EnergyPlus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ENERGYPLUS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENERGYPLUS_2_ENDPOINT = _val
        break
_ENERGYPLUS_2_AVAILABLE = bool(_ENERGYPLUS_2_ENDPOINT)
_ENERGYPLUS_2_IMPORT_ERROR = None if _ENERGYPLUS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NREL/EnergyPlus adapter"
)


_logger = logging.getLogger("oktimas.energyplus_2")


def is_energyplus_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENERGYPLUS_2_AVAILABLE


def energyplus_2_memory_add(text: str, namespace: str = "energyplus_2") -> str:
    """Store a note in the OKTIMAS memory layer under the NREL/EnergyPlus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def energyplus_2_memory_search(query: str, namespace: str = "energyplus_2", k: int = 3) -> list:
    """Search OKTIMAS memory for NREL/EnergyPlus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def energyplus_2_get_info() -> dict:
    """Return NREL/EnergyPlus integration info for discovery/registry."""
    return {
        "name": "NREL/EnergyPlus",
        "repo": "https://github.com/NatLabRockies/EnergyPlus",
        "license": "unverified",
        "kind": "adapter",
        "available": _ENERGYPLUS_2_AVAILABLE,
        "load_error": _ENERGYPLUS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_energyplus_2_available",
            "energyplus_2_memory_add",
            "energyplus_2_memory_search",
        ],
    }


__all__ = [
    "is_energyplus_2_available",
    "energyplus_2_memory_add",
    "energyplus_2_memory_search",
    "energyplus_2_get_info",
]

if _ENERGYPLUS_2_AVAILABLE:
    _logger.info("NREL/EnergyPlus adapter configured")
else:
    _logger.debug("NREL/EnergyPlus adapter not configured")
