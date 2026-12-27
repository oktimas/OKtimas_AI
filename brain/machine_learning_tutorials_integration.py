"""Machine-Learning-Tutorials integration for OKTIMAS.

Machine-Learning-Tutorials (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ujjwalkarn/Machine-Learning-Tutorials

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MACHINE_LEARNING_TUTORIALS_URL',)
_MACHINE_LEARNING_TUTORIALS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MACHINE_LEARNING_TUTORIALS_ENDPOINT = _val
        break
_MACHINE_LEARNING_TUTORIALS_AVAILABLE = bool(_MACHINE_LEARNING_TUTORIALS_ENDPOINT)
_MACHINE_LEARNING_TUTORIALS_IMPORT_ERROR = None if _MACHINE_LEARNING_TUTORIALS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Machine-Learning-Tutorials adapter"
)


_logger = logging.getLogger("oktimas.machine_learning_tutorials")


def is_machine_learning_tutorials_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MACHINE_LEARNING_TUTORIALS_AVAILABLE


def machine_learning_tutorials_memory_add(text: str, namespace: str = "machine_learning_tutorials") -> str:
    """Store a note in the OKTIMAS memory layer under the Machine-Learning-Tutorials namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def machine_learning_tutorials_memory_search(query: str, namespace: str = "machine_learning_tutorials", k: int = 3) -> list:
    """Search OKTIMAS memory for Machine-Learning-Tutorials notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def machine_learning_tutorials_get_info() -> dict:
    """Return Machine-Learning-Tutorials integration info for discovery/registry."""
    return {
        "name": "Machine-Learning-Tutorials",
        "repo": "https://github.com/ujjwalkarn/Machine-Learning-Tutorials",
        "license": "unverified",
        "kind": "adapter",
        "available": _MACHINE_LEARNING_TUTORIALS_AVAILABLE,
        "load_error": _MACHINE_LEARNING_TUTORIALS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_machine_learning_tutorials_available",
            "machine_learning_tutorials_memory_add",
            "machine_learning_tutorials_memory_search",
        ],
    }


__all__ = [
    "is_machine_learning_tutorials_available",
    "machine_learning_tutorials_memory_add",
    "machine_learning_tutorials_memory_search",
    "machine_learning_tutorials_get_info",
]

if _MACHINE_LEARNING_TUTORIALS_AVAILABLE:
    _logger.info("Machine-Learning-Tutorials adapter configured")
else:
    _logger.debug("Machine-Learning-Tutorials adapter not configured")
