"""Mamba integration for OKTIMAS.

Mamba (Apache-2.0) [B159] — optional Python package bridge with OKTIMAS memory.
https://github.com/state-spaces/mamba

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MAMBA_AVAILABLE = False
_MAMBA_IMPORT_ERROR = None
try:
    import mamba_ssm  # type: ignore
    _MAMBA_AVAILABLE = True
    _MAMBA_IMPORT_ERROR = None
except Exception as exc:
    _MAMBA_AVAILABLE = False
    _MAMBA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mamba")
_ENV_REQUIRED = ()


def is_mamba_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MAMBA_AVAILABLE


def mamba_memory_add(text: str, namespace: str = "mamba") -> str:
    """Store a note in the OKTIMAS memory layer under the Mamba namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mamba_memory_search(query: str, namespace: str = "mamba", k: int = 3) -> list:
    """Search OKTIMAS memory for Mamba notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mamba_get_info() -> dict:
    """Return Mamba integration info for discovery/registry."""
    info = {
        "name": "Mamba",
        "repo": "https://github.com/state-spaces/mamba",
        "license": "Apache-2.0",
        "package": "mamba-ssm",
        "available": _MAMBA_AVAILABLE,
        "load_error": _MAMBA_IMPORT_ERROR,
        "capabilities": [
            "is_mamba_available",
            "mamba_memory_add",
            "mamba_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mamba_available",
    "mamba_memory_add",
    "mamba_memory_search",
    "mamba_get_info",
]

if _MAMBA_AVAILABLE:
    _logger.info("Mamba integration loaded")
else:
    _logger.debug("Mamba not available - no-op bridge")
