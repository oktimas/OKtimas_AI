"""optuna integration for OKTIMAS.

optuna (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/optuna/optuna

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPTUNA_OPTUNA_URL',)
_OPTUNA_OPTUNA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPTUNA_OPTUNA_ENDPOINT = _val
        break
_OPTUNA_OPTUNA_AVAILABLE = bool(_OPTUNA_OPTUNA_ENDPOINT)
_OPTUNA_OPTUNA_IMPORT_ERROR = None if _OPTUNA_OPTUNA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the optuna adapter"
)


_logger = logging.getLogger("oktimas.optuna_optuna")


def is_optuna_optuna_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPTUNA_OPTUNA_AVAILABLE


def optuna_optuna_memory_add(text: str, namespace: str = "optuna_optuna") -> str:
    """Store a note in the OKTIMAS memory layer under the optuna namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def optuna_optuna_memory_search(query: str, namespace: str = "optuna_optuna", k: int = 3) -> list:
    """Search OKTIMAS memory for optuna notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def optuna_optuna_get_info() -> dict:
    """Return optuna integration info for discovery/registry."""
    return {
        "name": "optuna",
        "repo": "https://github.com/optuna/optuna",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPTUNA_OPTUNA_AVAILABLE,
        "load_error": _OPTUNA_OPTUNA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_optuna_optuna_available",
            "optuna_optuna_memory_add",
            "optuna_optuna_memory_search",
        ],
    }


__all__ = [
    "is_optuna_optuna_available",
    "optuna_optuna_memory_add",
    "optuna_optuna_memory_search",
    "optuna_optuna_get_info",
]

if _OPTUNA_OPTUNA_AVAILABLE:
    _logger.info("optuna adapter configured")
else:
    _logger.debug("optuna adapter not configured")
