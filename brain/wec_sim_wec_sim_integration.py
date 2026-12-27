"""WEC-Sim/WEC-Sim integration for OKTIMAS.

WEC-Sim/WEC-Sim (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WEC-Sim/WEC-Sim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEC_SIM_WEC_SIM_URL',)
_WEC_SIM_WEC_SIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEC_SIM_WEC_SIM_ENDPOINT = _val
        break
_WEC_SIM_WEC_SIM_AVAILABLE = bool(_WEC_SIM_WEC_SIM_ENDPOINT)
_WEC_SIM_WEC_SIM_IMPORT_ERROR = None if _WEC_SIM_WEC_SIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WEC-Sim/WEC-Sim adapter"
)


_logger = logging.getLogger("oktimas.wec_sim_wec_sim")


def is_wec_sim_wec_sim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEC_SIM_WEC_SIM_AVAILABLE


def wec_sim_wec_sim_memory_add(text: str, namespace: str = "wec_sim_wec_sim") -> str:
    """Store a note in the OKTIMAS memory layer under the WEC-Sim/WEC-Sim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wec_sim_wec_sim_memory_search(query: str, namespace: str = "wec_sim_wec_sim", k: int = 3) -> list:
    """Search OKTIMAS memory for WEC-Sim/WEC-Sim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wec_sim_wec_sim_get_info() -> dict:
    """Return WEC-Sim/WEC-Sim integration info for discovery/registry."""
    return {
        "name": "WEC-Sim/WEC-Sim",
        "repo": "https://github.com/WEC-Sim/WEC-Sim",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEC_SIM_WEC_SIM_AVAILABLE,
        "load_error": _WEC_SIM_WEC_SIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wec_sim_wec_sim_available",
            "wec_sim_wec_sim_memory_add",
            "wec_sim_wec_sim_memory_search",
        ],
    }


__all__ = [
    "is_wec_sim_wec_sim_available",
    "wec_sim_wec_sim_memory_add",
    "wec_sim_wec_sim_memory_search",
    "wec_sim_wec_sim_get_info",
]

if _WEC_SIM_WEC_SIM_AVAILABLE:
    _logger.info("WEC-Sim/WEC-Sim adapter configured")
else:
    _logger.debug("WEC-Sim/WEC-Sim adapter not configured")
