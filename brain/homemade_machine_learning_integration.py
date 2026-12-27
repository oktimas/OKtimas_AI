"""homemade-machine-learning integration for OKTIMAS.

homemade-machine-learning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trekhleb/homemade-machine-learning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOMEMADE_MACHINE_LEARNING_URL',)
_HOMEMADE_MACHINE_LEARNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOMEMADE_MACHINE_LEARNING_ENDPOINT = _val
        break
_HOMEMADE_MACHINE_LEARNING_AVAILABLE = bool(_HOMEMADE_MACHINE_LEARNING_ENDPOINT)
_HOMEMADE_MACHINE_LEARNING_IMPORT_ERROR = None if _HOMEMADE_MACHINE_LEARNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the homemade-machine-learning adapter"
)


_logger = logging.getLogger("oktimas.homemade_machine_learning")


def is_homemade_machine_learning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOMEMADE_MACHINE_LEARNING_AVAILABLE


def homemade_machine_learning_memory_add(text: str, namespace: str = "homemade_machine_learning") -> str:
    """Store a note in the OKTIMAS memory layer under the homemade-machine-learning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def homemade_machine_learning_memory_search(query: str, namespace: str = "homemade_machine_learning", k: int = 3) -> list:
    """Search OKTIMAS memory for homemade-machine-learning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def homemade_machine_learning_get_info() -> dict:
    """Return homemade-machine-learning integration info for discovery/registry."""
    return {
        "name": "homemade-machine-learning",
        "repo": "https://github.com/trekhleb/homemade-machine-learning",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOMEMADE_MACHINE_LEARNING_AVAILABLE,
        "load_error": _HOMEMADE_MACHINE_LEARNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_homemade_machine_learning_available",
            "homemade_machine_learning_memory_add",
            "homemade_machine_learning_memory_search",
        ],
    }


__all__ = [
    "is_homemade_machine_learning_available",
    "homemade_machine_learning_memory_add",
    "homemade_machine_learning_memory_search",
    "homemade_machine_learning_get_info",
]

if _HOMEMADE_MACHINE_LEARNING_AVAILABLE:
    _logger.info("homemade-machine-learning adapter configured")
else:
    _logger.debug("homemade-machine-learning adapter not configured")
