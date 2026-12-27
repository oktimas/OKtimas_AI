"""Optuna integration for OKTIMAS.

Optuna (MIT) [B325] — optional Python package bridge with OKTIMAS memory.
https://github.com/optuna/optuna

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPTUNA_AVAILABLE = False
_OPTUNA_IMPORT_ERROR = None
try:
    import optuna  # type: ignore
    _OPTUNA_AVAILABLE = True
    _OPTUNA_IMPORT_ERROR = None
except Exception as exc:
    _OPTUNA_AVAILABLE = False
    _OPTUNA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.optuna")
_ENV_REQUIRED = ()


def is_optuna_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPTUNA_AVAILABLE


def optuna_memory_add(text: str, namespace: str = "optuna") -> str:
    """Store a note in the OKTIMAS memory layer under the Optuna namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def optuna_memory_search(query: str, namespace: str = "optuna", k: int = 3) -> list:
    """Search OKTIMAS memory for Optuna notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def optuna_get_info() -> dict:
    """Return Optuna integration info for discovery/registry."""
    info = {
        "name": "Optuna",
        "repo": "https://github.com/optuna/optuna",
        "license": "MIT",
        "package": "optuna",
        "available": _OPTUNA_AVAILABLE,
        "load_error": _OPTUNA_IMPORT_ERROR,
        "capabilities": [
            "is_optuna_available",
            "optuna_memory_add",
            "optuna_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_optuna_available",
    "optuna_memory_add",
    "optuna_memory_search",
    "optuna_get_info",
]

if _OPTUNA_AVAILABLE:
    _logger.info("Optuna integration loaded")
else:
    _logger.debug("Optuna not available - no-op bridge")
