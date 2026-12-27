"""PowerModels.jl integration for OKTIMAS.

PowerModels.jl (unverified) [818] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lanl-ansi/PowerModels.jl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_POWERMODELS_JL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POWERMODELS_JL_ENDPOINT = _val
        break
_POWERMODELS_JL_AVAILABLE = bool(_POWERMODELS_JL_ENDPOINT)
_POWERMODELS_JL_IMPORT_ERROR = None if _POWERMODELS_JL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PowerModels.jl adapter"
)


_logger = logging.getLogger("oktimas.powermodels_jl")


def is_powermodels_jl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POWERMODELS_JL_AVAILABLE


def powermodels_jl_memory_add(text: str, namespace: str = "powermodels_jl") -> str:
    """Store a note in the OKTIMAS memory layer under the PowerModels.jl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def powermodels_jl_memory_search(query: str, namespace: str = "powermodels_jl", k: int = 3) -> list:
    """Search OKTIMAS memory for PowerModels.jl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def powermodels_jl_get_info() -> dict:
    """Return PowerModels.jl integration info for discovery/registry."""
    return {
        "name": "PowerModels.jl",
        "repo": "https://github.com/lanl-ansi/PowerModels.jl",
        "license": "unverified",
        "kind": "adapter",
        "available": _POWERMODELS_JL_AVAILABLE,
        "load_error": _POWERMODELS_JL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_powermodels_jl_available",
            "powermodels_jl_memory_add",
            "powermodels_jl_memory_search",
        ],
    }


__all__ = [
    "is_powermodels_jl_available",
    "powermodels_jl_memory_add",
    "powermodels_jl_memory_search",
    "powermodels_jl_get_info",
]

if _POWERMODELS_JL_AVAILABLE:
    _logger.info("PowerModels.jl adapter configured")
else:
    _logger.debug("PowerModels.jl adapter not configured")
