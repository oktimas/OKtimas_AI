"""ITensor/ITensors.jl integration for OKTIMAS.

ITensor/ITensors.jl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ITensor/ITensors.jl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ITENSOR_ITENSORS_JL_URL',)
_ITENSOR_ITENSORS_JL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ITENSOR_ITENSORS_JL_ENDPOINT = _val
        break
_ITENSOR_ITENSORS_JL_AVAILABLE = bool(_ITENSOR_ITENSORS_JL_ENDPOINT)
_ITENSOR_ITENSORS_JL_IMPORT_ERROR = None if _ITENSOR_ITENSORS_JL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ITensor/ITensors.jl adapter"
)


_logger = logging.getLogger("oktimas.itensor_itensors_jl")


def is_itensor_itensors_jl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ITENSOR_ITENSORS_JL_AVAILABLE


def itensor_itensors_jl_memory_add(text: str, namespace: str = "itensor_itensors_jl") -> str:
    """Store a note in the OKTIMAS memory layer under the ITensor/ITensors.jl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def itensor_itensors_jl_memory_search(query: str, namespace: str = "itensor_itensors_jl", k: int = 3) -> list:
    """Search OKTIMAS memory for ITensor/ITensors.jl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def itensor_itensors_jl_get_info() -> dict:
    """Return ITensor/ITensors.jl integration info for discovery/registry."""
    return {
        "name": "ITensor/ITensors.jl",
        "repo": "https://github.com/ITensor/ITensors.jl",
        "license": "unverified",
        "kind": "adapter",
        "available": _ITENSOR_ITENSORS_JL_AVAILABLE,
        "load_error": _ITENSOR_ITENSORS_JL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_itensor_itensors_jl_available",
            "itensor_itensors_jl_memory_add",
            "itensor_itensors_jl_memory_search",
        ],
    }


__all__ = [
    "is_itensor_itensors_jl_available",
    "itensor_itensors_jl_memory_add",
    "itensor_itensors_jl_memory_search",
    "itensor_itensors_jl_get_info",
]

if _ITENSOR_ITENSORS_JL_AVAILABLE:
    _logger.info("ITensor/ITensors.jl adapter configured")
else:
    _logger.debug("ITensor/ITensors.jl adapter not configured")
