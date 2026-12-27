"""PowerGridModel/power-grid-model integration for OKTIMAS.

PowerGridModel/power-grid-model (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/powergridmodel/power-grid-model

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POWERGRIDMODEL_POWER_GRID_MODEL_URL',)
_POWERGRIDMODEL_POWER_GRID_MODEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POWERGRIDMODEL_POWER_GRID_MODEL_ENDPOINT = _val
        break
_POWERGRIDMODEL_POWER_GRID_MODEL_AVAILABLE = bool(_POWERGRIDMODEL_POWER_GRID_MODEL_ENDPOINT)
_POWERGRIDMODEL_POWER_GRID_MODEL_IMPORT_ERROR = None if _POWERGRIDMODEL_POWER_GRID_MODEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PowerGridModel/power-grid-model adapter"
)


_logger = logging.getLogger("oktimas.powergridmodel_power_grid_model")


def is_powergridmodel_power_grid_model_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POWERGRIDMODEL_POWER_GRID_MODEL_AVAILABLE


def powergridmodel_power_grid_model_memory_add(text: str, namespace: str = "powergridmodel_power_grid_model") -> str:
    """Store a note in the OKTIMAS memory layer under the PowerGridModel/power-grid-model namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def powergridmodel_power_grid_model_memory_search(query: str, namespace: str = "powergridmodel_power_grid_model", k: int = 3) -> list:
    """Search OKTIMAS memory for PowerGridModel/power-grid-model notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def powergridmodel_power_grid_model_get_info() -> dict:
    """Return PowerGridModel/power-grid-model integration info for discovery/registry."""
    return {
        "name": "PowerGridModel/power-grid-model",
        "repo": "https://github.com/powergridmodel/power-grid-model",
        "license": "unverified",
        "kind": "adapter",
        "available": _POWERGRIDMODEL_POWER_GRID_MODEL_AVAILABLE,
        "load_error": _POWERGRIDMODEL_POWER_GRID_MODEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_powergridmodel_power_grid_model_available",
            "powergridmodel_power_grid_model_memory_add",
            "powergridmodel_power_grid_model_memory_search",
        ],
    }


__all__ = [
    "is_powergridmodel_power_grid_model_available",
    "powergridmodel_power_grid_model_memory_add",
    "powergridmodel_power_grid_model_memory_search",
    "powergridmodel_power_grid_model_get_info",
]

if _POWERGRIDMODEL_POWER_GRID_MODEL_AVAILABLE:
    _logger.info("PowerGridModel/power-grid-model adapter configured")
else:
    _logger.debug("PowerGridModel/power-grid-model adapter not configured")
