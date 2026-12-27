"""Habitat-Sim integration for OKTIMAS.

Habitat-Sim (unverified) [536] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/habitat-sim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HABITAT_SIM_URL',)
_HABITAT_SIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HABITAT_SIM_ENDPOINT = _val
        break
_HABITAT_SIM_AVAILABLE = bool(_HABITAT_SIM_ENDPOINT)
_HABITAT_SIM_IMPORT_ERROR = None if _HABITAT_SIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Habitat-Sim adapter"
)


_logger = logging.getLogger("oktimas.habitat_sim")


def is_habitat_sim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HABITAT_SIM_AVAILABLE


def habitat_sim_memory_add(text: str, namespace: str = "habitat_sim") -> str:
    """Store a note in the OKTIMAS memory layer under the Habitat-Sim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def habitat_sim_memory_search(query: str, namespace: str = "habitat_sim", k: int = 3) -> list:
    """Search OKTIMAS memory for Habitat-Sim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def habitat_sim_get_info() -> dict:
    """Return Habitat-Sim integration info for discovery/registry."""
    return {
        "name": "Habitat-Sim",
        "repo": "https://github.com/facebookresearch/habitat-sim",
        "license": "unverified",
        "kind": "adapter",
        "available": _HABITAT_SIM_AVAILABLE,
        "load_error": _HABITAT_SIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_habitat_sim_available",
            "habitat_sim_memory_add",
            "habitat_sim_memory_search",
        ],
    }


__all__ = [
    "is_habitat_sim_available",
    "habitat_sim_memory_add",
    "habitat_sim_memory_search",
    "habitat_sim_get_info",
]

if _HABITAT_SIM_AVAILABLE:
    _logger.info("Habitat-Sim adapter configured")
else:
    _logger.debug("Habitat-Sim adapter not configured")
