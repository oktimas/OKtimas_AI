"""Legged Gym integration for OKTIMAS.

Legged robot RL training (Isaac Gym).
https://github.com/leggedrobotics/legged_gym

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEGGED_GYM_DIR',)
_LEGGED_GYM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEGGED_GYM_ENDPOINT = _val
        break
_LEGGED_GYM_AVAILABLE = bool(_LEGGED_GYM_ENDPOINT)
_LEGGED_GYM_IMPORT_ERROR = None if _LEGGED_GYM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Legged Gym adapter"
)


_logger = logging.getLogger("oktimas.legged_gym")


def is_legged_gym_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEGGED_GYM_AVAILABLE


def legged_gym_memory_add(text: str, namespace: str = "legged_gym") -> str:
    """Store a note in the OKTIMAS memory layer under the Legged Gym namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def legged_gym_memory_search(query: str, namespace: str = "legged_gym", k: int = 3) -> list:
    """Search OKTIMAS memory for Legged Gym notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def legged_gym_get_info() -> dict:
    """Return Legged Gym integration info for discovery/registry."""
    return {
        "name": "Legged Gym",
        "repo": "https://github.com/leggedrobotics/legged_gym",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _LEGGED_GYM_AVAILABLE,
        "load_error": _LEGGED_GYM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_legged_gym_available",
            "legged_gym_memory_add",
            "legged_gym_memory_search",
        ],
    }


__all__ = [
    "is_legged_gym_available",
    "legged_gym_memory_add",
    "legged_gym_memory_search",
    "legged_gym_get_info",
]

if _LEGGED_GYM_AVAILABLE:
    _logger.info("Legged Gym adapter configured")
else:
    _logger.debug("Legged Gym adapter not configured")
