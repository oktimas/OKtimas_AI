"""Sim integration for OKTIMAS.

Sim (Apache-2.0) [B65] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/simstudioai/sim

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIM_URL',)
_SIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIM_ENDPOINT = _val
        break
_SIM_AVAILABLE = bool(_SIM_ENDPOINT)
_SIM_IMPORT_ERROR = None if _SIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sim adapter"
)


_logger = logging.getLogger("oktimas.sim")


def is_sim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIM_AVAILABLE


def sim_memory_add(text: str, namespace: str = "sim") -> str:
    """Store a note in the OKTIMAS memory layer under the Sim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sim_memory_search(query: str, namespace: str = "sim", k: int = 3) -> list:
    """Search OKTIMAS memory for Sim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sim_get_info() -> dict:
    """Return Sim integration info for discovery/registry."""
    return {
        "name": "Sim",
        "repo": "https://github.com/simstudioai/sim",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SIM_AVAILABLE,
        "load_error": _SIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sim_available",
            "sim_memory_add",
            "sim_memory_search",
        ],
    }


__all__ = [
    "is_sim_available",
    "sim_memory_add",
    "sim_memory_search",
    "sim_get_info",
]

if _SIM_AVAILABLE:
    _logger.info("Sim adapter configured")
else:
    _logger.debug("Sim adapter not configured")
