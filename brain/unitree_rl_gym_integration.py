"""Unitree RL Gym integration for OKTIMAS.

Unitree RL Gym (unverified) [539] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unitreerobotics/unitree_rl_gym

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNITREE_RL_GYM_URL',)
_UNITREE_RL_GYM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNITREE_RL_GYM_ENDPOINT = _val
        break
_UNITREE_RL_GYM_AVAILABLE = bool(_UNITREE_RL_GYM_ENDPOINT)
_UNITREE_RL_GYM_IMPORT_ERROR = None if _UNITREE_RL_GYM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Unitree RL Gym adapter"
)


_logger = logging.getLogger("oktimas.unitree_rl_gym")


def is_unitree_rl_gym_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNITREE_RL_GYM_AVAILABLE


def unitree_rl_gym_memory_add(text: str, namespace: str = "unitree_rl_gym") -> str:
    """Store a note in the OKTIMAS memory layer under the Unitree RL Gym namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unitree_rl_gym_memory_search(query: str, namespace: str = "unitree_rl_gym", k: int = 3) -> list:
    """Search OKTIMAS memory for Unitree RL Gym notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unitree_rl_gym_get_info() -> dict:
    """Return Unitree RL Gym integration info for discovery/registry."""
    return {
        "name": "Unitree RL Gym",
        "repo": "https://github.com/unitreerobotics/unitree_rl_gym",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNITREE_RL_GYM_AVAILABLE,
        "load_error": _UNITREE_RL_GYM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unitree_rl_gym_available",
            "unitree_rl_gym_memory_add",
            "unitree_rl_gym_memory_search",
        ],
    }


__all__ = [
    "is_unitree_rl_gym_available",
    "unitree_rl_gym_memory_add",
    "unitree_rl_gym_memory_search",
    "unitree_rl_gym_get_info",
]

if _UNITREE_RL_GYM_AVAILABLE:
    _logger.info("Unitree RL Gym adapter configured")
else:
    _logger.debug("Unitree RL Gym adapter not configured")
