"""machine-learning-systems-design integration for OKTIMAS.

machine-learning-systems-design (unverified) [1381] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chiphuyen/machine-learning-systems-design

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MACHINE_LEARNING_SYSTEMS_DESIGN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MACHINE_LEARNING_SYSTEMS_DESIGN_ENDPOINT = _val
        break
_MACHINE_LEARNING_SYSTEMS_DESIGN_AVAILABLE = bool(_MACHINE_LEARNING_SYSTEMS_DESIGN_ENDPOINT)
_MACHINE_LEARNING_SYSTEMS_DESIGN_IMPORT_ERROR = None if _MACHINE_LEARNING_SYSTEMS_DESIGN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the machine-learning-systems-design adapter"
)


_logger = logging.getLogger("oktimas.machine_learning_systems_design")


def is_machine_learning_systems_design_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MACHINE_LEARNING_SYSTEMS_DESIGN_AVAILABLE


def machine_learning_systems_design_memory_add(text: str, namespace: str = "machine_learning_systems_design") -> str:
    """Store a note in the OKTIMAS memory layer under the machine-learning-systems-design namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def machine_learning_systems_design_memory_search(query: str, namespace: str = "machine_learning_systems_design", k: int = 3) -> list:
    """Search OKTIMAS memory for machine-learning-systems-design notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def machine_learning_systems_design_get_info() -> dict:
    """Return machine-learning-systems-design integration info for discovery/registry."""
    return {
        "name": "machine-learning-systems-design",
        "repo": "https://github.com/chiphuyen/machine-learning-systems-design",
        "license": "unverified",
        "kind": "adapter",
        "available": _MACHINE_LEARNING_SYSTEMS_DESIGN_AVAILABLE,
        "load_error": _MACHINE_LEARNING_SYSTEMS_DESIGN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_machine_learning_systems_design_available",
            "machine_learning_systems_design_memory_add",
            "machine_learning_systems_design_memory_search",
        ],
    }


__all__ = [
    "is_machine_learning_systems_design_available",
    "machine_learning_systems_design_memory_add",
    "machine_learning_systems_design_memory_search",
    "machine_learning_systems_design_get_info",
]

if _MACHINE_LEARNING_SYSTEMS_DESIGN_AVAILABLE:
    _logger.info("machine-learning-systems-design adapter configured")
else:
    _logger.debug("machine-learning-systems-design adapter not configured")
