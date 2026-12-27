"""global-hydrodynamics/CaMa-Flood integration for OKTIMAS.

global-hydrodynamics/CaMa-Flood (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/global-hydrodynamics/cama-flood

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_URL',)
_GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_ENDPOINT = _val
        break
_GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_AVAILABLE = bool(_GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_ENDPOINT)
_GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_IMPORT_ERROR = None if _GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the global-hydrodynamics/CaMa-Flood adapter"
)


_logger = logging.getLogger("oktimas.global_hydrodynamics_cama_flood")


def is_global_hydrodynamics_cama_flood_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_AVAILABLE


def global_hydrodynamics_cama_flood_memory_add(text: str, namespace: str = "global_hydrodynamics_cama_flood") -> str:
    """Store a note in the OKTIMAS memory layer under the global-hydrodynamics/CaMa-Flood namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def global_hydrodynamics_cama_flood_memory_search(query: str, namespace: str = "global_hydrodynamics_cama_flood", k: int = 3) -> list:
    """Search OKTIMAS memory for global-hydrodynamics/CaMa-Flood notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def global_hydrodynamics_cama_flood_get_info() -> dict:
    """Return global-hydrodynamics/CaMa-Flood integration info for discovery/registry."""
    return {
        "name": "global-hydrodynamics/CaMa-Flood",
        "repo": "https://github.com/global-hydrodynamics/cama-flood",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_AVAILABLE,
        "load_error": _GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_global_hydrodynamics_cama_flood_available",
            "global_hydrodynamics_cama_flood_memory_add",
            "global_hydrodynamics_cama_flood_memory_search",
        ],
    }


__all__ = [
    "is_global_hydrodynamics_cama_flood_available",
    "global_hydrodynamics_cama_flood_memory_add",
    "global_hydrodynamics_cama_flood_memory_search",
    "global_hydrodynamics_cama_flood_get_info",
]

if _GLOBAL_HYDRODYNAMICS_CAMA_FLOOD_AVAILABLE:
    _logger.info("global-hydrodynamics/CaMa-Flood adapter configured")
else:
    _logger.debug("global-hydrodynamics/CaMa-Flood adapter not configured")
