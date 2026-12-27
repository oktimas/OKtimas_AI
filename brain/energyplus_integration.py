"""EnergyPlus integration for OKTIMAS.

EnergyPlus (BSD-3-Clause) [317] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NREL/EnergyPlus

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ENERGYPLUS_DIR',)
_ENERGYPLUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENERGYPLUS_ENDPOINT = _val
        break
_ENERGYPLUS_AVAILABLE = bool(_ENERGYPLUS_ENDPOINT)
_ENERGYPLUS_IMPORT_ERROR = None if _ENERGYPLUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EnergyPlus adapter"
)


_logger = logging.getLogger("oktimas.energyplus")


def is_energyplus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENERGYPLUS_AVAILABLE


def energyplus_memory_add(text: str, namespace: str = "energyplus") -> str:
    """Store a note in the OKTIMAS memory layer under the EnergyPlus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def energyplus_memory_search(query: str, namespace: str = "energyplus", k: int = 3) -> list:
    """Search OKTIMAS memory for EnergyPlus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def energyplus_get_info() -> dict:
    """Return EnergyPlus integration info for discovery/registry."""
    return {
        "name": "EnergyPlus",
        "repo": "https://github.com/NREL/EnergyPlus",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _ENERGYPLUS_AVAILABLE,
        "load_error": _ENERGYPLUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_energyplus_available",
            "energyplus_memory_add",
            "energyplus_memory_search",
        ],
    }


__all__ = [
    "is_energyplus_available",
    "energyplus_memory_add",
    "energyplus_memory_search",
    "energyplus_get_info",
]

if _ENERGYPLUS_AVAILABLE:
    _logger.info("EnergyPlus adapter configured")
else:
    _logger.debug("EnergyPlus adapter not configured")
