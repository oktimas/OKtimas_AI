"""Isaac GR00T integration for OKTIMAS.

Isaac GR00T (unverified) [519] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/Isaac-GR00T

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ISAAC_GR00T_URL',)
_ISAAC_GR00T_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ISAAC_GR00T_ENDPOINT = _val
        break
_ISAAC_GR00T_AVAILABLE = bool(_ISAAC_GR00T_ENDPOINT)
_ISAAC_GR00T_IMPORT_ERROR = None if _ISAAC_GR00T_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Isaac GR00T adapter"
)


_logger = logging.getLogger("oktimas.isaac_gr00t")


def is_isaac_gr00t_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ISAAC_GR00T_AVAILABLE


def isaac_gr00t_memory_add(text: str, namespace: str = "isaac_gr00t") -> str:
    """Store a note in the OKTIMAS memory layer under the Isaac GR00T namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def isaac_gr00t_memory_search(query: str, namespace: str = "isaac_gr00t", k: int = 3) -> list:
    """Search OKTIMAS memory for Isaac GR00T notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def isaac_gr00t_get_info() -> dict:
    """Return Isaac GR00T integration info for discovery/registry."""
    return {
        "name": "Isaac GR00T",
        "repo": "https://github.com/NVIDIA/Isaac-GR00T",
        "license": "unverified",
        "kind": "adapter",
        "available": _ISAAC_GR00T_AVAILABLE,
        "load_error": _ISAAC_GR00T_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_isaac_gr00t_available",
            "isaac_gr00t_memory_add",
            "isaac_gr00t_memory_search",
        ],
    }


__all__ = [
    "is_isaac_gr00t_available",
    "isaac_gr00t_memory_add",
    "isaac_gr00t_memory_search",
    "isaac_gr00t_get_info",
]

if _ISAAC_GR00T_AVAILABLE:
    _logger.info("Isaac GR00T adapter configured")
else:
    _logger.debug("Isaac GR00T adapter not configured")
