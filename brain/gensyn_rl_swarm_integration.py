"""Gensyn RL Swarm integration for OKTIMAS.

Gensyn RL Swarm (unverified) [417] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gensyn-ai/rl-swarm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENSYN_RL_SWARM_URL',)
_GENSYN_RL_SWARM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENSYN_RL_SWARM_ENDPOINT = _val
        break
_GENSYN_RL_SWARM_AVAILABLE = bool(_GENSYN_RL_SWARM_ENDPOINT)
_GENSYN_RL_SWARM_IMPORT_ERROR = None if _GENSYN_RL_SWARM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Gensyn RL Swarm adapter"
)


_logger = logging.getLogger("oktimas.gensyn_rl_swarm")


def is_gensyn_rl_swarm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENSYN_RL_SWARM_AVAILABLE


def gensyn_rl_swarm_memory_add(text: str, namespace: str = "gensyn_rl_swarm") -> str:
    """Store a note in the OKTIMAS memory layer under the Gensyn RL Swarm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gensyn_rl_swarm_memory_search(query: str, namespace: str = "gensyn_rl_swarm", k: int = 3) -> list:
    """Search OKTIMAS memory for Gensyn RL Swarm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gensyn_rl_swarm_get_info() -> dict:
    """Return Gensyn RL Swarm integration info for discovery/registry."""
    return {
        "name": "Gensyn RL Swarm",
        "repo": "https://github.com/gensyn-ai/rl-swarm",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENSYN_RL_SWARM_AVAILABLE,
        "load_error": _GENSYN_RL_SWARM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gensyn_rl_swarm_available",
            "gensyn_rl_swarm_memory_add",
            "gensyn_rl_swarm_memory_search",
        ],
    }


__all__ = [
    "is_gensyn_rl_swarm_available",
    "gensyn_rl_swarm_memory_add",
    "gensyn_rl_swarm_memory_search",
    "gensyn_rl_swarm_get_info",
]

if _GENSYN_RL_SWARM_AVAILABLE:
    _logger.info("Gensyn RL Swarm adapter configured")
else:
    _logger.debug("Gensyn RL Swarm adapter not configured")
