"""MuJoCo Playground integration for OKTIMAS.

MuJoCo Playground (unverified) [525] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-deepmind/mujoco_playground

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MUJOCO_PLAYGROUND_URL',)
_MUJOCO_PLAYGROUND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MUJOCO_PLAYGROUND_ENDPOINT = _val
        break
_MUJOCO_PLAYGROUND_AVAILABLE = bool(_MUJOCO_PLAYGROUND_ENDPOINT)
_MUJOCO_PLAYGROUND_IMPORT_ERROR = None if _MUJOCO_PLAYGROUND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MuJoCo Playground adapter"
)


_logger = logging.getLogger("oktimas.mujoco_playground")


def is_mujoco_playground_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MUJOCO_PLAYGROUND_AVAILABLE


def mujoco_playground_memory_add(text: str, namespace: str = "mujoco_playground") -> str:
    """Store a note in the OKTIMAS memory layer under the MuJoCo Playground namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mujoco_playground_memory_search(query: str, namespace: str = "mujoco_playground", k: int = 3) -> list:
    """Search OKTIMAS memory for MuJoCo Playground notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mujoco_playground_get_info() -> dict:
    """Return MuJoCo Playground integration info for discovery/registry."""
    return {
        "name": "MuJoCo Playground",
        "repo": "https://github.com/google-deepmind/mujoco_playground",
        "license": "unverified",
        "kind": "adapter",
        "available": _MUJOCO_PLAYGROUND_AVAILABLE,
        "load_error": _MUJOCO_PLAYGROUND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mujoco_playground_available",
            "mujoco_playground_memory_add",
            "mujoco_playground_memory_search",
        ],
    }


__all__ = [
    "is_mujoco_playground_available",
    "mujoco_playground_memory_add",
    "mujoco_playground_memory_search",
    "mujoco_playground_get_info",
]

if _MUJOCO_PLAYGROUND_AVAILABLE:
    _logger.info("MuJoCo Playground adapter configured")
else:
    _logger.debug("MuJoCo Playground adapter not configured")
