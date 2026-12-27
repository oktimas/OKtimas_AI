"""sim integration for OKTIMAS.

sim (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/simstudioai/sim

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIMSTUDIOAI_SIM_URL',)
_SIMSTUDIOAI_SIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIMSTUDIOAI_SIM_ENDPOINT = _val
        break
_SIMSTUDIOAI_SIM_AVAILABLE = bool(_SIMSTUDIOAI_SIM_ENDPOINT)
_SIMSTUDIOAI_SIM_IMPORT_ERROR = None if _SIMSTUDIOAI_SIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sim adapter"
)


_logger = logging.getLogger("oktimas.simstudioai_sim")


def is_simstudioai_sim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIMSTUDIOAI_SIM_AVAILABLE


def simstudioai_sim_memory_add(text: str, namespace: str = "simstudioai_sim") -> str:
    """Store a note in the OKTIMAS memory layer under the sim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def simstudioai_sim_memory_search(query: str, namespace: str = "simstudioai_sim", k: int = 3) -> list:
    """Search OKTIMAS memory for sim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def simstudioai_sim_get_info() -> dict:
    """Return sim integration info for discovery/registry."""
    return {
        "name": "sim",
        "repo": "https://github.com/simstudioai/sim",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SIMSTUDIOAI_SIM_AVAILABLE,
        "load_error": _SIMSTUDIOAI_SIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_simstudioai_sim_available",
            "simstudioai_sim_memory_add",
            "simstudioai_sim_memory_search",
        ],
    }


__all__ = [
    "is_simstudioai_sim_available",
    "simstudioai_sim_memory_add",
    "simstudioai_sim_memory_search",
    "simstudioai_sim_get_info",
]

if _SIMSTUDIOAI_SIM_AVAILABLE:
    _logger.info("sim adapter configured")
else:
    _logger.debug("sim adapter not configured")
